import { useEffect, useMemo, useState } from 'react'
import type { EChartsOption } from 'echarts'
import { api } from './api'
import { Chart } from './components/Chart'
import type { Backtest, CityDetail, CitySummary } from './types'
import './styles.css'

const dimensionLabels: Record<string, string> = {
  early_attention: '早期关注',
  spread_acceleration: '传播加速度',
  travel_intent: '旅游意图',
  unique_content: '内容资产',
  capacity: '供给承载',
  event_trigger: '事件触发',
  reputation: '用户口碑',
  novelty: '新颖度',
}

const metricLabels: Record<string, string> = {
  hit_rate_at_3: 'Hit Rate@3',
  precision_at_3: 'Precision@3',
  recall_at_3: 'Recall@3',
  ndcg_at_3: 'NDCG@3',
  mean_lead_days: '平均提前量',
  false_positive_rate_at_3: '误报率@3',
  brier_score: 'Brier 分数',
}

function formatPercent(value: number) {
  return `${Math.round(value * 100)}%`
}

function App() {
  const [cities, setCities] = useState<CitySummary[]>([])
  const [selected, setSelected] = useState<CityDetail | null>(null)
  const [compareId, setCompareId] = useState('')
  const [backtest, setBacktest] = useState<Backtest | null>(null)
  const [meta, setMeta] = useState<{ disclaimer: string; data_updated_at: string; method: string } | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.cities(), api.backtest(), api.meta()])
      .then(async ([cityRows, backtestResult, metaResult]) => {
        setCities(cityRows)
        setBacktest(backtestResult)
        setMeta(metaResult)
        if (cityRows[0]) {
          setSelected(await api.city(cityRows[0].city_id))
          setCompareId(cityRows[1]?.city_id ?? cityRows[0].city_id)
        }
      })
      .catch((reason: Error) => setError(reason.message))
  }, [])

  const compareCity = cities.find((city) => city.city_id === compareId)

  const trendOption = useMemo<EChartsOption>(() => ({
    animation: false,
    tooltip: { trigger: 'axis' },
    legend: { data: ['搜索关注', '旅游意图', '事件触发'], bottom: 0 },
    grid: { left: 42, right: 20, top: 20, bottom: 48 },
    xAxis: {
      type: 'category',
      data: selected?.history.map((item) => item.date.slice(5)) ?? [],
      axisLabel: { interval: 9, color: '#68756f' },
      axisLine: { lineStyle: { color: '#dfe6e2' } },
    },
    yAxis: { type: 'value', name: '演示指数', max: 100, splitLine: { lineStyle: { color: '#edf1ef' } } },
    series: [
      { name: '搜索关注', type: 'line', smooth: true, showSymbol: false, data: selected?.history.map((item) => item.attention) ?? [], lineStyle: { color: '#0e6b57', width: 3 } },
      { name: '旅游意图', type: 'line', smooth: true, showSymbol: false, data: selected?.history.map((item) => item.intent) ?? [], lineStyle: { color: '#d4892c', width: 2 } },
      { name: '事件触发', type: 'line', smooth: true, showSymbol: false, data: selected?.history.map((item) => item.event) ?? [], lineStyle: { color: '#54768b', width: 2 } },
    ],
  }), [selected])

  const dimensionOption = useMemo<EChartsOption>(() => {
    const entries = Object.entries(selected?.dimensions ?? {})
    return {
      animation: false,
      grid: { left: 88, right: 22, top: 12, bottom: 24 },
      xAxis: { type: 'value', max: 100, splitLine: { lineStyle: { color: '#edf1ef' } } },
      yAxis: { type: 'category', data: entries.map(([key]) => dimensionLabels[key]).reverse(), axisLine: { show: false }, axisTick: { show: false } },
      series: [{
        type: 'bar',
        data: entries.map(([, value]) => value).reverse(),
        barWidth: 15,
        itemStyle: { color: '#176c59', borderRadius: [0, 4, 4, 0] },
        label: { show: true, position: 'right', formatter: '{c}' },
      }],
    }
  }, [selected])

  async function selectCity(id: string) {
    try {
      setSelected(await api.city(id))
      document.querySelector('#city-detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : '未知错误')
    }
  }

  if (error) {
    return <main className="fatal"><h1>暂时无法读取演示数据</h1><p>{error}</p><p>请确认后端已在 8000 端口启动。</p></main>
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand-mark">CP</div>
        <div>
          <div className="brand">热城先知 <span>CityPulse AI</span></div>
          <div className="brand-subtitle">去哪儿企业命题 · 小城旅游热度早期决策系统</div>
        </div>
        <nav><a href="#ranking">城市雷达</a><a href="#backtest">历史回测</a><a href="#method">方法与合规</a></nav>
      </header>

      <main>
        <section className="notice">
          <span className="notice-tag">DEMO · 演示数据</span>
          <strong>{meta?.disclaimer ?? '当前结果用于产品和模型能力演示，不构成真实商业预测。'}</strong>
          <span>数据截止：{meta?.data_updated_at ?? '加载中'}</span>
        </section>

        <section className="hero">
          <div className="hero-copy">
            <p className="eyebrow">从滞后热搜，前移到早期行动</p>
            <h1>在城市爆火前，<br />看见需求真正开始转化。</h1>
            <p>融合传播、搜索、旅游意图、供给承载、事件与口碑信号，识别 7-30 天热度拐点，并给出可解释证据和去哪儿运营动作。</p>
            <div className="hero-actions"><a className="primary-button" href="#ranking">查看今日候选</a><a className="text-button" href="#backtest">了解回测边界 →</a></div>
          </div>
          <div className="hero-panel">
            <div className="panel-label">今日最高 CityPulse 指数</div>
            <div className="hero-score"><strong>{cities[0]?.citypulse_index ?? '--'}</strong><span>/100</span></div>
            <div className="hero-city">{cities[0]?.city_name ?? '加载中'} · {cities[0]?.tagline ?? ''}</div>
            <div className="signal-row"><span>30 日概率</span><strong>{cities[0] ? formatPercent(cities[0].probabilities['30']) : '--'}</strong></div>
            <div className="signal-row"><span>预测置信度</span><strong>{cities[0]?.confidence ?? '--'}%</strong></div>
            <div className="signal-row"><span>行动等级</span><strong>{(cities[0]?.citypulse_index ?? 0) >= 72 ? 'L3 准备' : 'L2 验证'}</strong></div>
          </div>
        </section>

        <section className="stat-grid">
          <div><span>候选城市池</span><strong>{cities.length || '--'}</strong><small>本次演示覆盖</small></div>
          <div><span>预测窗口</span><strong>7 / 14 / 30</strong><small>天</small></div>
          <div><span>信号维度</span><strong>8</strong><small>含承载与风险</small></div>
          <div><span>决策闭环</span><strong>5</strong><small>发现至风险监控</small></div>
        </section>

        <section className="section" id="ranking">
          <div className="section-heading"><div><p className="eyebrow">CITY RADAR</p><h2>候选城市热度雷达</h2></div><p>排名同时考虑“想不想去”和“接不接得住”，新颖度校正抑制常年热门城市惯性。</p></div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>排名</th><th>城市</th><th>CityPulse</th><th>7 天</th><th>14 天</th><th>30 天</th><th>趋势</th><th>风险</th><th></th></tr></thead>
              <tbody>{cities.map((city) => <tr key={city.city_id} className={selected?.city_id === city.city_id ? 'active-row' : ''}>
                <td><span className="rank">{String(city.rank).padStart(2, '0')}</span></td>
                <td><strong>{city.city_name}</strong><small>{city.province} · {city.tagline}</small></td>
                <td><span className="index-pill">{city.citypulse_index}</span></td>
                <td>{formatPercent(city.probabilities['7'])}</td><td>{formatPercent(city.probabilities['14'])}</td><td><strong>{formatPercent(city.probabilities['30'])}</strong></td>
                <td><span className="trend-dot" />{city.trend}</td><td><span className={`risk risk-${city.risk_level}`}>{city.risk_level}</span></td>
                <td><button className="row-button" onClick={() => selectCity(city.city_id)}>查看 →</button></td>
              </tr>)}</tbody>
            </table>
          </div>
        </section>

        {selected && <section className="section detail-section" id="city-detail">
          <div className="detail-header">
            <div><p className="eyebrow">RANK {String(selected.rank).padStart(2, '0')} · {selected.province}</p><h2>{selected.city_name}</h2><p>{selected.tagline}</p></div>
            <div className="score-lockup"><strong>{selected.citypulse_index}</strong><span>CityPulse<br />城市爆火指数</span></div>
            <div className="probability-list">{(['7', '14', '30'] as const).map((window) => <div key={window}><span>{window} 天爆火概率</span><strong>{formatPercent(selected.probabilities[window])}</strong><div className="bar"><i style={{ width: `${selected.probabilities[window] * 100}%` }} /></div></div>)}</div>
          </div>

          <div className="chart-grid">
            <article className="card wide"><div className="card-title"><div><h3>早期信号趋势</h3><p>最近 60 日 · 单位：演示指数</p></div><span className="synthetic-badge">演示数据</span></div><Chart option={trendOption} height={310} /></article>
            <article className="card"><div className="card-title"><div><h3>八维指数拆解</h3><p>权重与风险扣分分开呈现</p></div></div><Chart option={dimensionOption} height={310} /></article>
          </div>

          <div className="insight-grid">
            <article className="card"><div className="card-title"><div><h3>为什么是这座城市</h3><p>等价特征贡献解释 · 非大模型臆测</p></div></div><div className="reason-list">{selected.explanations.map((item) => <div key={item.feature}><span className="reason-score">+{item.contribution}</span><div><strong>{item.label}</strong><p>{item.reason}</p></div></div>)}</div></article>
            <article className="card action-card"><div className="card-title"><div><h3>去哪儿行动建议</h3><p>{selected.action_plan.level} · {selected.action_plan.window}</p></div></div><ol>{selected.action_plan.actions.map((action) => <li key={action}>{action}</li>)}</ol><div className="avoid"><strong>行动护栏</strong><p>{selected.action_plan.avoid}</p></div></article>
            <article className="card"><div className="card-title"><div><h3>风险监控</h3><p>风险扣分 {selected.risk_penalty} · 异常分 {selected.anomaly_score}</p></div><span className={`risk risk-${selected.risk_level}`}>{selected.risk_level}风险</span></div><ul className="risk-list">{selected.action_plan.risks.map((risk) => <li key={risk}>{risk}</li>)}</ul><div className="confidence"><span>预测置信度</span><strong>{selected.confidence}%</strong></div></article>
          </div>
        </section>}

        <section className="section compare-section">
          <div className="section-heading"><div><p className="eyebrow">CITY COMPARE</p><h2>同屏对比，不只比热度</h2></div><label>对比城市<select value={compareId} onChange={(event) => setCompareId(event.target.value)}>{cities.filter((city) => city.city_id !== selected?.city_id).map((city) => <option key={city.city_id} value={city.city_id}>{city.city_name}</option>)}</select></label></div>
          <div className="compare-grid">{[selected, compareCity].filter(Boolean).map((city) => <article className="compare-card" key={city!.city_id}><div><span>{city!.province}</span><h3>{city!.city_name}</h3><p>{city!.tagline}</p></div><strong className="compare-score">{city!.citypulse_index}</strong><dl><div><dt>30 日概率</dt><dd>{formatPercent(city!.probabilities['30'])}</dd></div><div><dt>置信度</dt><dd>{city!.confidence}%</dd></div><div><dt>风险</dt><dd>{city!.risk_level}</dd></div></dl></article>)}</div>
        </section>

        {backtest && <section className="section dark-section" id="backtest">
          <div className="section-heading light"><div><p className="eyebrow">BACKTEST</p><h2>先冻结时间，再谈提前量</h2></div><p>{backtest.protocol}</p></div>
          <div className="backtest-note">模拟回测 · {backtest.disclaimer}</div>
          <div className="metric-grid">{Object.entries(backtest.metrics).map(([key, value]) => <div key={key}><span>{metricLabels[key] ?? key}</span><strong>{key.includes('rate') || key.includes('precision') || key.includes('recall') || key.includes('ndcg') ? formatPercent(value) : key === 'mean_lead_days' ? `${value} 天` : value}</strong></div>)}</div>
          <div className="case-grid">{backtest.cases.map((item) => <article key={item.city}><div><span>模拟预测截止</span><strong>{item.cutoff}</strong></div><h3>{item.city}</h3><p>Top {item.rank} · 模拟概率 {formatPercent(item.probability)}</p><div className="lead">提前 <strong>{item.lead_days}</strong> 天</div></article>)}</div>
        </section>}

        <section className="section method-section" id="method">
          <div className="section-heading"><div><p className="eyebrow">METHOD & GOVERNANCE</p><h2>数值模型负责预测，规则负责守住边界</h2></div><p>{meta?.method}</p></div>
          <div className="method-grid">
            <div><span>01</span><h3>多源同向</h3><p>传播、搜索与旅游意图共同上升才形成强证据，降低单平台噪声。</p></div>
            <div><span>02</span><h3>时间防泄漏</h3><p>所有特征只看到预测截止日，训练、校准和回测按时间前后切分。</p></div>
            <div><span>03</span><h3>承载先行</h3><p>酒店、交通、价格和投诉风险进入指数，避免“预测对了，运营错了”。</p></div>
            <div><span>04</span><h3>人机共决</h3><p>系统只触发观察、验证、准备，营销和供给动作必须人工复核。</p></div>
          </div>
        </section>
      </main>

      <footer><div><strong>热城先知 · CityPulse AI</strong><p>AI for Future Talent 2026 · 去哪儿企业命题参赛原型</p></div><div><span>DEMO_MODE=true</span><span>is_synthetic=true</span><span>MIT License</span></div></footer>
    </div>
  )
}

export default App

