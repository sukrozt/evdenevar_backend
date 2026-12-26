# Evde Ne Var – backend

FastAPI + SQLite.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

uvicorn main:app --reload   # http://127.0.0.1:8000/docs
python -m pytest
```

Veritabanı varsayılan olarak bu klasördeki `evdenevar.db` dosyasıdır; başka bir
adres için `DATABASE_URL` ortam değişkenini kullanın.

Bir mekan silinince odaları, bir oda silinince eşyaları da silinir.
