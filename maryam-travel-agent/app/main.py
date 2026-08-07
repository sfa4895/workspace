import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.config import get_settings
from app.db import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    await init_db()
    logger.info("Ma'lumotlar bazasi tayyor")
    yield


app = FastAPI(
    title="Maryam Travel — Raqobatchilar tahlili agenti",
    description="Telegram raqobatchilar kanallarini kuzatuvchi AI-agent",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Maryam Travel — Raqobatchilar tahlili</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f0f4f8; color: #1a202c; }
    .header { background: linear-gradient(135deg, #1e3a5f, #2d6a9f); color: white; padding: 24px 32px; }
    .header h1 { font-size: 1.5rem; }
    .header p { opacity: 0.85; margin-top: 4px; font-size: 0.9rem; }
    .container { max-width: 1200px; margin: 0 auto; padding: 24px; }
    .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 24px; }
    .stat-card { background: white; border-radius: 12px; padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    .stat-card .label { font-size: 0.85rem; color: #718096; }
    .stat-card .value { font-size: 2rem; font-weight: 700; color: #2d6a9f; margin-top: 4px; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
    @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
    .card { background: white; border-radius: 12px; padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    .card h2 { font-size: 1.1rem; margin-bottom: 16px; color: #2d3748; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; }
    .list-item { padding: 10px 0; border-bottom: 1px solid #f0f0f0; display: flex; justify-content: space-between; align-items: center; }
    .list-item:last-child { border-bottom: none; }
    .badge { background: #ebf4ff; color: #2d6a9f; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem; font-weight: 600; }
    .badge.promo { background: #fef3c7; color: #d97706; }
    .badge.cheapest { background: #d1fae5; color: #059669; }
    .post-text { font-size: 0.85rem; color: #4a5568; max-width: 70%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .channel-name { font-weight: 600; color: #2d6a9f; }
    .loading { text-align: center; padding: 40px; color: #718096; }
    .actions { margin-bottom: 24px; display: flex; gap: 12px; flex-wrap: wrap; }
    .btn { background: #2d6a9f; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-size: 0.9rem; }
    .btn:hover { background: #1e3a5f; }
    .btn.secondary { background: #e2e8f0; color: #2d3748; }
    .btn.secondary:hover { background: #cbd5e0; }
  </style>
</head>
<body>
  <div class="header">
    <h1>Maryam Travel — Raqobatchilar tahlili agenti</h1>
    <p>Telegram raqobatchilar faoliyatini real-time kuzatish va AI tahlil</p>
  </div>
  <div class="container">
    <div class="actions">
      <button class="btn" onclick="generateReport('daily')">Kunlik hisobot</button>
      <button class="btn" onclick="generateReport('weekly')">Haftalik hisobot</button>
      <button class="btn secondary" onclick="loadDashboard()">Yangilash</button>
    </div>
    <div id="stats" class="stats"><div class="loading">Yuklanmoqda...</div></div>
    <div class="grid">
      <div class="card" id="channels-card"><h2>Eng faol raqobatchilar (7 kun)</h2><div id="channels-list" class="loading">...</div></div>
      <div class="card" id="destinations-card"><h2>Eng ko'p taklif qilinayotgan yo'nalishlar</h2><div id="destinations-list" class="loading">...</div></div>
      <div class="card" id="cheapest-card"><h2>Eng arzon takliflar</h2><div id="cheapest-list" class="loading">...</div></div>
      <div class="card" id="posts-card"><h2>So'nggi postlar</h2><div id="posts-list" class="loading">...</div></div>
    </div>
  </div>
  <script>
    async function loadDashboard() {
      try {
        const res = await fetch('/api/dashboard');
        const data = await res.json();
        renderStats(data);
        renderChannels(data.week.top_active_channels);
        renderDestinations(data.week.top_destinations);
        renderCheapest(data.week.cheapest_offers);
        renderPosts(data.recent_posts);
      } catch (e) {
        document.getElementById('stats').innerHTML = '<div class="loading">Ma\\'lumot yuklashda xatolik</div>';
      }
    }

    function renderStats(data) {
      document.getElementById('stats').innerHTML = `
        <div class="stat-card"><div class="label">Kuzatilayotgan kanallar</div><div class="value">${data.totals.channels}</div></div>
        <div class="stat-card"><div class="label">Jami postlar</div><div class="value">${data.totals.posts}</div></div>
        <div class="stat-card"><div class="label">Ajratilgan turlar</div><div class="value">${data.totals.tours}</div></div>
        <div class="stat-card"><div class="label">Bugungi postlar</div><div class="value">${data.today.total_posts}</div></div>
        <div class="stat-card"><div class="label">Bugungi aksiyalar</div><div class="value">${data.today.promotions}</div></div>
      `;
    }

    function renderChannels(channels) {
      const el = document.getElementById('channels-list');
      if (!channels.length) { el.innerHTML = '<div class="loading">Ma\\'lumot yo\\'q</div>'; return; }
      el.innerHTML = channels.map(c => `
        <div class="list-item">
          <span class="channel-name">@${c.channel}</span>
          <span class="badge">${c.posts} post</span>
        </div>
      `).join('');
    }

    function renderDestinations(dests) {
      const el = document.getElementById('destinations-list');
      if (!dests.length) { el.innerHTML = '<div class="loading">Ma\\'lumot yo\\'q</div>'; return; }
      el.innerHTML = dests.map(d => `
        <div class="list-item">
          <span>${d.destination}</span>
          <span class="badge">${d.count} ta</span>
        </div>
      `).join('');
    }

    function renderCheapest(offers) {
      const el = document.getElementById('cheapest-list');
      if (!offers.length) { el.innerHTML = '<div class="loading">Ma\\'lumot yo\\'q</div>'; return; }
      el.innerHTML = offers.map(o => `
        <div class="list-item">
          <span>${o.destination} <small>@${o.channel}</small></span>
          <span class="badge cheapest">$${o.price_usd}</span>
        </div>
      `).join('');
    }

    function renderPosts(posts) {
      const el = document.getElementById('posts-list');
      if (!posts.length) { el.innerHTML = '<div class="loading">Ma\\'lumot yo\\'q</div>'; return; }
      el.innerHTML = posts.map(p => `
        <div class="list-item">
          <span class="post-text"><span class="channel-name">@${p.channel}</span> ${p.text}</span>
          <span class="badge">${p.status}</span>
        </div>
      `).join('');
    }

    async function generateReport(type) {
      const res = await fetch(`/api/reports/generate/${type}`, { method: 'POST' });
      const data = await res.json();
      alert(data.summary);
    }

    loadDashboard();
    setInterval(loadDashboard, 60000);
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return DASHBOARD_HTML


@app.get("/health")
async def health():
    return {"status": "ok", "service": "maryam-travel-agent"}
