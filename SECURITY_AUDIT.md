# Security Audit Report

## Critical Issues

### 1. Insecure Default Cookie Key (FIXED)
**Location:** `app.py:39`
**Issue:** Default fallback `"default_dev_key_PLEASE_CHANGE"` is insecure if `COOKIE_KEY` env var is not set.
**Fix:** Raise an error if COOKIE_KEY is not set in production.

### 2. No Input Validation for Scan Target (FIXED)
**Location:** `app.py:87-115`
**Issue:** User-provided scan target is passed directly to external APIs without validation.
**Risk:** Could be used to probe internal networks or abuse external APIs.
**Fix:** Added input validation to restrict scan targets to valid email addresses or domain names.

### 3. Unsafe File Name from User Input (FIXED)
**Location:** `app.py:158`
**Issue:** `file_name=f"report_{scan_target}.pdf"` uses raw user input in filename.
**Risk:** Path traversal or special character issues.
**Fix:** Sanitize scan_target before using in filename.

## Medium Issues

### 4. No Email Validation on Signup (FIXED)
**Location:** `app.py:53-66`
**Issue:** Email address is not validated before insertion into database.
**Fix:** Added basic email format validation.

### 5. No Password Strength Requirements (FIXED)
**Location:** `app.py:54-58`
**Issue:** Users can set weak passwords.
**Fix:** Added minimum password length requirement (8 characters).

### 6. Verbose Error Messages
**Location:** `app.py:22, 65`
**Issue:** Full exception details are exposed to users.
**Recommendation:** Log detailed errors server-side, show generic messages to users.

### 7. Hardcoded URLs in Billing
**Location:** `utils/billing.py:32-33`
**Issue:** Success/cancel URLs are hardcoded.
**Recommendation:** Move to environment variables.

## Low Issues

### 8. Long Session Cookie Expiry
**Location:** `app.py:40`
**Issue:** 30-day cookie expiry increases session hijacking window.
**Recommendation:** Consider shorter expiry with refresh mechanism.

### 9. No Rate Limiting on Signup
**Location:** `app.py:55-66`
**Issue:** No protection against signup spam.
**Recommendation:** Add rate limiting or CAPTCHA.

### 10. All Users Loaded at Startup
**Location:** `app.py:26`
**Issue:** Fetching all users on app load doesn't scale and exposes all hashes in memory.
**Recommendation:** Implement direct authentication against database.

## Best Practices Applied

- Passwords are properly hashed using bcrypt (via streamlit-authenticator)
- API keys are loaded from environment variables
- Quota system uses fail-safe (deny on error)
- HTTPS is expected (external APIs)
