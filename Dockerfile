# ==============================================================================
# TALENTTRACK ENTERPRISE SAAS — PRODUCTION DOCKERFILE (NO BUILD STEP NEEDED)
# ==============================================================================

FROM node:20-alpine
WORKDIR /app
ENV NODE_ENV=production
ENV PORT=5000

COPY package*.json ./
RUN npm ci --only=production

COPY . .

RUN addgroup -g 1001 -S nodejs && adduser -S nodejs -u 1001
USER nodejs

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:5000/api/healthcheck || exit 1

CMD ["node", "server.js"]
