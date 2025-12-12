# chat-summary-v2

## backend

- fastapi

run:
```bash
cd backend
pip install -r requirements.txt # or use uv
uvicorn app.main:app --reload
```

api document: http://localhost:8000/docs

## frontend

- vite
- react

run:
```bash
cd frontend
npm install
npm run dev
```

build:
```bash
cd frontend
npm run build
```

## reference

- [Modern Full-Stack Setup](https://dev.to/stamigos/modern-full-stack-setup-fastapi-reactjs-vite-mui-with-typescript-2mef)
- [full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template/blob/master/backend/README.md)
