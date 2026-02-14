# Test Login Credentials

For easy development and testing, use these credentials to login:

## Admin/Owner Account

```
Email:    admin@test.com
Password: admin123
```

**Agency:** Test Agency
**Role:** Owner (Full access)

---

## How to Reset Test Data

If you need to recreate the test user, run:

```bash
docker-compose exec backend python seed_data.py
```

This script will:
- Check if the test user exists
- Create it if it doesn't exist
- Skip creation if it already exists

---

## Login URLs

- **Frontend:** http://localhost:3000
- **Backend API Docs:** http://localhost:8000/docs

Enjoy testing! 🎉
