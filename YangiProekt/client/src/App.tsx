import { useEffect, useState } from "react";
import api from "./api/client";

type HealthResponse = {
  status: string;
  message: string;
  timestamp: string;
};

function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<HealthResponse>("/health")
      .then((res) => setHealth(res.data))
      .catch(() => setError("Serverga ulanib bo'lmadi. Server ishga tushirilganini tekshiring."));
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-indigo-950 text-white">
      <div className="mx-auto flex min-h-screen max-w-4xl flex-col items-center justify-center px-6 text-center">
        <span className="mb-4 rounded-full border border-indigo-400/40 bg-indigo-500/10 px-4 py-1 text-sm text-indigo-300">
          React + Vite + Tailwind + Express
        </span>
        <h1 className="bg-gradient-to-r from-indigo-300 via-sky-300 to-emerald-300 bg-clip-text text-5xl font-extrabold tracking-tight text-transparent sm:text-6xl">
          Yangi Proekt
        </h1>
        <p className="mt-6 max-w-xl text-lg text-slate-300">
          Full-stack loyiha tayyor. Client Vite dev serverda, server esa Express
          ustida ishlaydi. O'z g'oyangizni shu yerdan boshlang.
        </p>

        <div className="mt-10 w-full max-w-md rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            Server holati
          </h2>
          {error ? (
            <p className="mt-3 text-rose-300">{error}</p>
          ) : health ? (
            <div className="mt-3 space-y-1 text-left">
              <p>
                <span className="inline-block h-2 w-2 rounded-full bg-emerald-400" />{" "}
                <span className="font-medium text-emerald-300">{health.status}</span>
              </p>
              <p className="text-slate-300">{health.message}</p>
              <p className="text-sm text-slate-500">{health.timestamp}</p>
            </div>
          ) : (
            <p className="mt-3 animate-pulse text-slate-400">Yuklanmoqda...</p>
          )}
        </div>

        <div className="mt-10 grid w-full max-w-2xl grid-cols-1 gap-4 sm:grid-cols-3">
          {[
            { title: "Client", desc: "React 18 + TypeScript + Tailwind CSS" },
            { title: "Server", desc: "Node.js + Express REST API" },
            { title: "Ishga tushirish", desc: "npm start — ikkalasi birga" },
          ].map((card) => (
            <div
              key={card.title}
              className="rounded-xl border border-white/10 bg-white/5 p-4 text-left transition hover:border-indigo-400/50 hover:bg-white/10"
            >
              <h3 className="font-semibold text-indigo-300">{card.title}</h3>
              <p className="mt-1 text-sm text-slate-400">{card.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default App;
