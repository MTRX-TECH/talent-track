"""
MTRX Animation Studio - Windows DPAPI Security & Token Vault Tests
Verifies:
  1. DPAPI roundtrip encryption and decryption.
  2. Raw SQLite database dump contains ZERO plaintext token strings.
  3. Multi-account and language-channel support (e.g. YouTube Tamil vs English channels).
  4. Unique constraint enforcement on (platform, account_name).
"""

import os
import pytest
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError
from app.database import SessionLocal, SQLITE_PATH
from app.models.publishing import OAuthToken
from app.security import encrypt_token, decrypt_token

@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()

def test_dpapi_roundtrip_encryption():
    plaintext = "ya29.a0AfH6SMD_real_secret_refresh_token_xyz987_tamil_channel"
    ciphertext = encrypt_token(plaintext)
    
    assert ciphertext != plaintext
    assert len(ciphertext) > len(plaintext)
    
    decrypted = decrypt_token(ciphertext)
    assert decrypted == plaintext

def test_no_plaintext_tokens_in_raw_database(db):
    """
    Critical Security Test:
    Ensures that when tokens are saved to the database, the plaintext secret
    NEVER appears anywhere in the raw bytes of the SQLite database file.
    """
    secret_token_val = "SECRET_SUPER_CONFIDENTIAL_TOKEN_VALUE_NO_LEAKS_12345"
    encrypted_val = encrypt_token(secret_token_val)

    # Clean existing token if any
    db.query(OAuthToken).filter(OAuthToken.platform == "youtube", OAuthToken.account_name == "vault_security_test").delete()
    db.commit()

    token_record = OAuthToken(
        platform="youtube",
        account_name="vault_security_test",
        account_id="channel_sec_test",
        access_token=encrypt_token("access_dummy"),
        refresh_token=encrypted_val,
        token_expiry=datetime.utcnow() + timedelta(days=7),
        scopes="https://www.googleapis.com/auth/youtube.upload"
    )
    db.add(token_record)
    db.commit()

    # Read raw database file bytes
    with open(SQLITE_PATH, "rb") as f:
        db_bytes = f.read()

    # Plaintext token MUST NOT be present anywhere in DB file
    assert secret_token_val.encode("utf-8") not in db_bytes

    # Decryption works via vault
    fetched = db.query(OAuthToken).filter(OAuthToken.platform == "youtube", OAuthToken.account_name == "vault_security_test").first()
    assert decrypt_token(fetched.refresh_token) == secret_token_val

    # Cleanup
    db.delete(fetched)
    db.commit()

def test_multi_account_and_language_channel_tokens(db):
    """
    Verifies that separate tokens can be stored for language channels
    (e.g., YouTube Tamil vs YouTube English) and constraint prevents duplicates.
    """
    # Clean up test records
    db.query(OAuthToken).filter(OAuthToken.account_name.in_(["youtube_ta", "youtube_en"])).delete()
    db.commit()

    tok_ta = OAuthToken(
        platform="youtube",
        account_name="youtube_ta",
        account_id="UC_tamil_channel_001",
        access_token=encrypt_token("acc_ta"),
        refresh_token=encrypt_token("ref_ta"),
        token_expiry=datetime.utcnow() + timedelta(days=7),
        scopes="https://www.googleapis.com/auth/youtube.upload"
    )
    tok_en = OAuthToken(
        platform="youtube",
        account_name="youtube_en",
        account_id="UC_english_channel_002",
        access_token=encrypt_token("acc_en"),
        refresh_token=encrypt_token("ref_en"),
        token_expiry=datetime.utcnow() + timedelta(days=7),
        scopes="https://www.googleapis.com/auth/youtube.upload"
    )
    db.add_all([tok_ta, tok_en])
    db.commit()

    # Both must exist simultaneously
    tokens = db.query(OAuthToken).filter(OAuthToken.account_name.in_(["youtube_ta", "youtube_en"])).all()
    assert len(tokens) == 2

    # Duplicate on (platform, account_name) must fail
    dup = OAuthToken(
        platform="youtube",
        account_name="youtube_ta",
        account_id="UC_another_id",
        access_token=encrypt_token("acc_dup"),
        refresh_token=encrypt_token("ref_dup"),
        token_expiry=datetime.utcnow() + timedelta(days=7),
        scopes="https://www.googleapis.com/auth/youtube.upload"
    )
    db.add(dup)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()

    # Cleanup
    db.query(OAuthToken).filter(OAuthToken.account_name.in_(["youtube_ta", "youtube_en"])).delete()
    db.commit()
