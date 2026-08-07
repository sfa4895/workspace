# Yangi Proekt

Full-stack loyiha: **React (Vite + TypeScript + Tailwind CSS)** client va **Express** server.

## Tuzilishi

```
YangiProekt/
├── client/          # React frontend (Vite, port 5173)
│   └── src/
│       ├── api/     # Axios API klient
│       ├── App.tsx  # Bosh sahifa
│       └── main.tsx
├── server/          # Express backend (port 3000)
│   ├── routes/      # API marshrutlar (/api/...)
│   └── server.js
└── package.json     # Ikkalasini birga ishga tushirish
```

## Ishga tushirish

1. Paketlarni o'rnatish:

```bash
npm run install-all
```

2. Client va serverni birga ishga tushirish:

```bash
npm start
```

- Client: http://localhost:5173
- Server API: http://localhost:3000/api/health

Client `/api` so'rovlarini serverga avtomatik proxy qiladi.

## Alohida ishga tushirish

```bash
npm run client   # faqat frontend
npm run server   # faqat backend (node --watch)
```

## Build

```bash
npm run build    # client production build (client/dist)
```

## Keyingi qadamlar

- `server/.env.example` faylini `server/.env` ga nusxalang va sozlang.
- Yangi API endpointlar uchun `server/routes/` ichiga router qo'shing.
- Yangi sahifalar uchun `client/src/` ichiga komponentlar qo'shing.
