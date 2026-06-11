import csv
import io
import json
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse, HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User, UserRole
from app.services.analytics_service import AnalyticsService
from fastapi.responses import RedirectResponse


router = APIRouter(prefix="/analytics", tags=["Analytics"])

_ANALYTICS_ROLES = (UserRole.ADMIN, UserRole.MINISTRY, UserRole.UNIVERSITY_STAFF)


@router.get("/summary")
async def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_ANALYTICS_ROLES)),
):
    """Общая сводка: число студентов, средний балл, % посещаемости"""
    return AnalyticsService.get_summary(db)


@router.get("/by-university")
async def get_by_university(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_ANALYTICS_ROLES)),
):
    """Статистика по каждому вузу отдельно"""
    return AnalyticsService.get_by_university(db)


@router.get("/enrollment-trend")
async def get_enrollment_trend(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*_ANALYTICS_ROLES)),
):
    """Динамика зачислений по годам"""
    return AnalyticsService.get_enrollment_trend(db)


@router.get("/export")
async def export_students_csv(
    university: Optional[str] = Query(None, description="Фильтр по вузу"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.MINISTRY)),
):
    """Экспорт списка студентов в CSV."""
    rows = AnalyticsService.get_students_for_export(db, university=university)

    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=["id", "student_id", "last_name", "first_name", "middle_name",
                    "university_name", "faculty_name", "group_name",
                    "enrollment_year", "status", "email", "phone"],
    )
    writer.writeheader()
    writer.writerows(rows)

    output.seek(0)
    filename = f"students_{'all' if not university else university}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/dashboard", response_class=HTMLResponse)
async def analytics_dashboard(
    db: Session = Depends(get_db),
    # current_user: User = Depends(require_roles(*_ANALYTICS_ROLES)),
):
    """
    Интерактивный HTML-дашборд с диаграммами.
    Открывается прямо в браузере: GET /api/v1/analytics/dashboard
    """
    summary = AnalyticsService.get_summary(db)
    by_uni = AnalyticsService.get_by_university(db)
    trend = AnalyticsService.get_enrollment_trend(db)
    by_status = summary.get("by_status", {})

    # Данные для графиков
    uni_labels = json.dumps([r["university"] for r in by_uni], ensure_ascii=False)
    uni_counts = json.dumps([r["student_count"] for r in by_uni])

    trend_years = json.dumps([r["year"] for r in trend])
    trend_enrolled = json.dumps([r["enrolled"] for r in trend])

    status_labels = json.dumps(list(by_status.keys()), ensure_ascii=False)
    status_values = json.dumps(list(by_status.values()))

    total = summary.get("total_students", 0)
    avg_grade = summary.get("average_grade") or "—"
    att_pct = summary.get("attendance_percent") or "—"

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ЕСУС ВРТ — Аналитика</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Geologica:wght@300;400;600;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

  :root {{
    --bg: #0b0f1a;
    --surface: #111827;
    --surface2: #1a2234;
    --border: #1e2d45;
    --accent: #3b82f6;
    --accent2: #06b6d4;
    --accent3: #8b5cf6;
    --gold: #f59e0b;
    --green: #10b981;
    --red: #ef4444;
    --text: #f1f5f9;
    --muted: #64748b;
    --card-glow: 0 0 40px rgba(59,130,246,0.08);
  }}

  body {{
    font-family: 'Geologica', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    overflow-x: hidden;
  }}

  /* ─── фоновая сетка ─── */
  body::before {{
    content: '';
    position: fixed;
    inset: 0;
    background-image:
      linear-gradient(rgba(59,130,246,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(59,130,246,0.03) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 0;
  }}

  .wrap {{
    position: relative;
    z-index: 1;
    max-width: 1280px;
    margin: 0 auto;
    padding: 48px 24px 80px;
  }}

  /* ─── шапка ─── */
  header {{
    display: flex;
    align-items: flex-end;
    gap: 20px;
    margin-bottom: 56px;
  }}

  .logo-block {{ display: flex; flex-direction: column; gap: 4px; }}

  .logo-title {{
    font-size: clamp(1.6rem, 3vw, 2.4rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #f1f5f9 30%, var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }}

  .logo-sub {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--muted);
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }}

  .header-badge {{
    margin-left: auto;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: var(--accent2);
    border: 1px solid var(--border);
    padding: 6px 14px;
    border-radius: 20px;
    background: rgba(6,182,212,0.06);
  }}

  /* ─── KPI-карточки ─── */
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin-bottom: 40px;
  }}

  .kpi {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 28px 24px;
    position: relative;
    overflow: hidden;
    box-shadow: var(--card-glow);
    transition: transform 0.2s, border-color 0.2s;
  }}
  .kpi:hover {{ transform: translateY(-3px); border-color: var(--accent); }}

  .kpi::after {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 16px 16px 0 0;
  }}
  .kpi.blue::after  {{ background: linear-gradient(90deg, var(--accent), var(--accent2)); }}
  .kpi.purple::after{{ background: linear-gradient(90deg, var(--accent3), #ec4899); }}
  .kpi.green::after {{ background: linear-gradient(90deg, var(--green), #84cc16); }}
  .kpi.gold::after  {{ background: linear-gradient(90deg, var(--gold), #f97316); }}

  .kpi-label {{
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 12px;
  }}

  .kpi-value {{
    font-size: clamp(2rem, 4vw, 2.8rem);
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1;
  }}
  .kpi.blue   .kpi-value {{ color: var(--accent2); }}
  .kpi.purple .kpi-value {{ color: #a78bfa; }}
  .kpi.green  .kpi-value {{ color: var(--green); }}
  .kpi.gold   .kpi-value {{ color: var(--gold); }}

  .kpi-desc {{
    margin-top: 8px;
    font-size: 0.78rem;
    color: var(--muted);
  }}

  /* ─── сетка графиков ─── */
  .charts-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto auto;
    gap: 24px;
  }}

  .chart-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 28px;
    box-shadow: var(--card-glow);
    transition: border-color 0.2s;
  }}
  .chart-card:hover {{ border-color: rgba(59,130,246,0.35); }}
  .chart-card.wide {{ grid-column: 1 / -1; }}

  .chart-title {{
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 6px;
  }}

  .chart-heading {{
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 24px;
  }}

  .chart-wrap {{ position: relative; height: 280px; }}
  .chart-wrap.tall {{ height: 320px; }}

  /* ─── подвал ─── */
  footer {{
    margin-top: 64px;
    text-align: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: var(--muted);
    letter-spacing: 0.08em;
  }}

  @media (max-width: 720px) {{
    .charts-grid {{ grid-template-columns: 1fr; }}
    .chart-card.wide {{ grid-column: 1; }}
  }}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <div class="logo-block">
      <div class="logo-title">ЕСУС ВРТ</div>
      <div class="logo-sub">Аналитический дашборд · Министерство образования РТ</div>
    </div>
    <div class="header-badge">Live data</div>
  </header>

  <!-- KPI -->
  <div class="kpi-row">
    <div class="kpi blue">
      <div class="kpi-label">Всего студентов</div>
      <div class="kpi-value">{total}</div>
      <div class="kpi-desc">Зарегистрировано в системе</div>
    </div>
    <div class="kpi purple">
      <div class="kpi-label">Средний балл</div>
      <div class="kpi-value">{avg_grade}</div>
      <div class="kpi-desc">По всем дисциплинам</div>
    </div>
    <div class="kpi green">
      <div class="kpi-label">Посещаемость</div>
      <div class="kpi-value">{att_pct}{"%" if att_pct != "—" else ""}</div>
      <div class="kpi-desc">Доля присутствующих</div>
    </div>
    <div class="kpi gold">
      <div class="kpi-label">Вузов в системе</div>
      <div class="kpi-value">{len(by_uni)}</div>
      <div class="kpi-desc">Подключено к платформе</div>
    </div>
  </div>

  <!-- Графики -->
  <div class="charts-grid">

    <!-- Студенты по вузам — горизонтальный бар -->
    <div class="chart-card wide">
      <div class="chart-title">Распределение</div>
      <div class="chart-heading">Студенты по вузам</div>
      <div class="chart-wrap tall">
        <canvas id="chartUni"></canvas>
      </div>
    </div>

    <!-- Динамика зачислений — линейный -->
    <div class="chart-card">
      <div class="chart-title">Динамика</div>
      <div class="chart-heading">Зачисления по годам</div>
      <div class="chart-wrap">
        <canvas id="chartTrend"></canvas>
      </div>
    </div>

    <!-- Статусы — кольцевая -->
    <div class="chart-card">
      <div class="chart-title">Контингент</div>
      <div class="chart-heading">Статусы студентов</div>
      <div class="chart-wrap">
        <canvas id="chartStatus"></canvas>
      </div>
    </div>

  </div>

  <footer>ЕСУС ВРТ v1.1.0 &nbsp;·&nbsp; Данные обновляются в реальном времени</footer>
</div>

<script>
const UNI_LABELS   = {uni_labels};
const UNI_COUNTS   = {uni_counts};
const TREND_YEARS  = {trend_years};
const TREND_DATA   = {trend_enrolled};
const STATUS_LABELS= {status_labels};
const STATUS_DATA  = {status_values};

// Общие настройки
Chart.defaults.color = '#64748b';
Chart.defaults.font.family = "'Geologica', sans-serif";

const PALETTE = ['#3b82f6','#06b6d4','#8b5cf6','#10b981','#f59e0b','#ef4444','#ec4899'];

// ── 1. Горизонтальный бар: студенты по вузам ──────────────────────────────
new Chart(document.getElementById('chartUni'), {{
  type: 'bar',
  data: {{
    labels: UNI_LABELS,
    datasets: [{{
      label: 'Студентов',
      data: UNI_COUNTS,
      backgroundColor: UNI_LABELS.map((_, i) => PALETTE[i % PALETTE.length] + 'cc'),
      borderColor:     UNI_LABELS.map((_, i) => PALETTE[i % PALETTE.length]),
      borderWidth: 1,
      borderRadius: 6,
      borderSkipped: false,
    }}]
  }},
  options: {{
    indexAxis: 'y',
    responsive: true,
    maintainAspectRatio: false,
    plugins: {{
      legend: {{ display: false }},
      tooltip: {{
        backgroundColor: '#1a2234',
        borderColor: '#1e2d45',
        borderWidth: 1,
        titleColor: '#f1f5f9',
        bodyColor: '#94a3b8',
        callbacks: {{
          label: ctx => ` ${{ctx.parsed.x}} студентов`
        }}
      }}
    }},
    scales: {{
      x: {{
        grid: {{ color: 'rgba(30,45,69,0.8)' }},
        ticks: {{ color: '#64748b' }},
        border: {{ color: '#1e2d45' }}
      }},
      y: {{
        grid: {{ display: false }},
        ticks: {{ color: '#94a3b8', font: {{ size: 12 }} }},
        border: {{ color: '#1e2d45' }}
      }}
    }}
  }}
}});

// ── 2. Линейный: динамика зачислений ──────────────────────────────────────
new Chart(document.getElementById('chartTrend'), {{
  type: 'line',
  data: {{
    labels: TREND_YEARS,
    datasets: [{{
      label: 'Зачислено',
      data: TREND_DATA,
      borderColor: '#06b6d4',
      backgroundColor: 'rgba(6,182,212,0.1)',
      borderWidth: 2.5,
      pointBackgroundColor: '#06b6d4',
      pointRadius: 5,
      pointHoverRadius: 8,
      fill: true,
      tension: 0.4,
    }}]
  }},
  options: {{
    responsive: true,
    maintainAspectRatio: false,
    plugins: {{
      legend: {{ display: false }},
      tooltip: {{
        backgroundColor: '#1a2234',
        borderColor: '#1e2d45',
        borderWidth: 1,
        titleColor: '#f1f5f9',
        bodyColor: '#94a3b8',
        callbacks: {{ label: ctx => ` ${{ctx.parsed.y}} чел.` }}
      }}
    }},
    scales: {{
      x: {{
        grid: {{ color: 'rgba(30,45,69,0.8)' }},
        ticks: {{ color: '#64748b' }},
        border: {{ color: '#1e2d45' }}
      }},
      y: {{
        grid: {{ color: 'rgba(30,45,69,0.8)' }},
        ticks: {{ color: '#64748b', stepSize: 1 }},
        border: {{ color: '#1e2d45' }},
        beginAtZero: true
      }}
    }}
  }}
}});

// ── 3. Кольцевая: статусы студентов ───────────────────────────────────────
new Chart(document.getElementById('chartStatus'), {{
  type: 'doughnut',
  data: {{
    labels: STATUS_LABELS,
    datasets: [{{
      data: STATUS_DATA,
      backgroundColor: ['#3b82f6cc','#10b981cc','#f59e0bcc','#ef4444cc'],
      borderColor:     ['#3b82f6',  '#10b981',  '#f59e0b',  '#ef4444'],
      borderWidth: 1.5,
      hoverOffset: 8,
    }}]
  }},
  options: {{
    responsive: true,
    maintainAspectRatio: false,
    cutout: '65%',
    plugins: {{
      legend: {{
        position: 'right',
        labels: {{
          color: '#94a3b8',
          padding: 16,
          font: {{ size: 12 }},
          usePointStyle: true,
          pointStyleWidth: 10,
        }}
      }},
      tooltip: {{
        backgroundColor: '#1a2234',
        borderColor: '#1e2d45',
        borderWidth: 1,
        titleColor: '#f1f5f9',
        bodyColor: '#94a3b8',
        callbacks: {{
          label: ctx => ` ${{ctx.label}}: ${{ctx.parsed}} чел.`
        }}
      }}
    }}
  }}
}});
</script>
</body>
</html>"""

    return HTMLResponse(content=html)