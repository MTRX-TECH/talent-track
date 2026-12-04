const cron = require('node-cron');
const mongoose = require('mongoose');

// Dedicated isolated collection for keep-alive heartbeats only.
// Never touches any application/user collections.
const keepAliveSchema = new mongoose.Schema(
  {
    timestamp: { type: Date, default: Date.now, index: true },
    status: { type: String, default: 'ok' }
  },
  { collection: 'keep_alive_logs', versionKey: false }
);

const KeepAliveLog =
  mongoose.models.KeepAliveLog || mongoose.model('KeepAliveLog', keepAliveSchema);

let lastRunDate = null;

/**
 * Daily MongoDB Atlas Keep-Alive Bot (Read + Write, 3-Day Rolling Window)
 * - Writes 1 timestamp document per day.
 * - Reads & retains only the latest 3 days of timestamps; deletes older ones
 *   solely from `keep_alive_logs` on the 4th+ day to stay well under 500 MB.
 */
async function performKeepAliveReadWrite() {
  try {
    if (mongoose.connection.readyState !== 1) {
      console.warn('[DB KEEP-ALIVE] Skipped: MongoDB is not connected.');
      return;
    }

    // 1. Read: Ping cluster
    await mongoose.connection.db.admin().ping();

    // 2. Write: Insert today's heartbeat timestamp
    await KeepAliveLog.create({ timestamp: new Date(), status: 'ok' });

    // 3. 3-Day Rolling Cleanup: Keep only the 3 most recent heartbeat docs
    const oldLogs = await KeepAliveLog.find()
      .sort({ timestamp: -1 })
      .skip(3)
      .select('_id')
      .lean();

    if (oldLogs.length > 0) {
      const idsToDelete = oldLogs.map((doc) => doc._id);
      await KeepAliveLog.deleteMany({ _id: { $in: idsToDelete } });
    }

    lastRunDate = new Date().toISOString().slice(0, 10);

    // 4. Optional Self-HTTP Ping (exercises Express gateway on Render)
    const selfUrl = process.env.RENDER_EXTERNAL_URL || process.env.SELF_URL;
    if (selfUrl) {
      fetch(`${selfUrl.replace(/\/$/, '')}/api/healthcheck`).catch(() => {});
    }

    console.log(
      `[DB KEEP-ALIVE] Daily read+write completed at ${new Date().toISOString()} (pruned ${oldLogs.length} old heartbeat(s)).`
    );
  } catch (err) {
    console.error('[DB KEEP-ALIVE] Error during daily read+write:', err.message);
  }
}

/**
 * Fallback trigger for /api/healthcheck (e.g. UptimeRobot pings).
 * Ensures the keep-alive read+write runs once per UTC day even if Render restarted.
 */
function ensureDailyKeepAlive() {
  const today = new Date().toISOString().slice(0, 10);
  if (lastRunDate !== today && mongoose.connection.readyState === 1) {
    performKeepAliveReadWrite();
  }
}

function startDbKeepAlive() {
  // Schedule once per day at 03:00 AM
  cron.schedule('0 3 * * *', () => {
    performKeepAliveReadWrite();
  });
  console.log('[DB KEEP-ALIVE] Scheduled daily read+write bot (03:00 AM, 3-day rolling window).');
}

module.exports = { startDbKeepAlive, performKeepAliveReadWrite, ensureDailyKeepAlive };
