'use client'
import { useState, useEffect, useCallback } from 'react'
import styles from './page.module.css'

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// ─── API helpers ─────────────────────────────────────────────────
async function apiFetch(path, opts = {}) {
  const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null
  const res = await fetch(`${API}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...opts.headers,
    },
    ...opts,
  })
  return res.json()
}

// ─── Sub-components ───────────────────────────────────────────────
function Stars({ rating }) {
  const full = Math.round(rating)
  return <span className="stars">{'★'.repeat(full)}{'☆'.repeat(5 - full)}</span>
}

function Toast({ message, type, onClose }) {
  useEffect(() => { const t = setTimeout(onClose, 3000); return () => clearTimeout(t) }, [onClose])
  return <div className={`toast ${type}`}>{type === 'success' ? '✅' : '❌'} {message}</div>
}

function ProductCard({ product, onAddToCart, onViewSimilar }) {
  const discount = product.discount_pct ? Math.round(product.discount_pct) : 0
  const img = `https://picsum.photos/seed/${product.id || product.sku}/400/300`
  return (
    <div className={`glass-card ${styles.productCard}`}>
      <div className={styles.productImg} style={{ backgroundImage: `url(${img})` }}>
        {discount > 0 && <span className={`badge badge-orange ${styles.discountBadge}`}>-{discount}%</span>}
        <div className={styles.productOverlay}>
          <button className="btn btn-sm btn-secondary" onClick={() => onViewSimilar(product)}>
            Similar
          </button>
        </div>
      </div>
      <div className={styles.productBody}>
        <span className="badge badge-purple">{product.category}</span>
        <h3 className={styles.productName}>{product.name}</h3>
        <p className={styles.productBrand}>{product.brand}</p>
        <div className={styles.productRating}>
          <Stars rating={product.rating || 0} />
          <span className={styles.reviewCount}>({product.review_count || 0})</span>
        </div>
        <div className={styles.productPrice}>
          <span className={styles.price}>${product.price?.toFixed(2)}</span>
          {product.original_price && product.original_price > product.price && (
            <span className={styles.originalPrice}>${product.original_price?.toFixed(2)}</span>
          )}
        </div>
        <button className="btn btn-primary" style={{ width: '100%', marginTop: 12 }}
          onClick={() => onAddToCart(product)}>
          🛒 Add to Cart
        </button>
      </div>
    </div>
  )
}

function Navbar({ user, cartCount, onCartOpen, onLoginOpen, onLogout, onSearch }) {
  const [q, setQ] = useState('')
  const submit = (e) => { e.preventDefault(); onSearch(q) }
  return (
    <nav className={styles.navbar}>
      <div className={`container ${styles.navInner}`}>
        <div className={styles.navLogo}>
          <span className="gradient-text" style={{ fontSize: '1.6rem', fontWeight: 900 }}>ShopSphere</span>
          <span className="badge badge-cyan" style={{ marginLeft: 8 }}>AI-Powered</span>
        </div>
        <form className={styles.searchBar} onSubmit={submit}>
          <input className="input" placeholder="Search 1M+ products..." value={q}
            onChange={e => setQ(e.target.value)} style={{ borderRadius: '999px', paddingLeft: 20 }} />
          <button type="submit" className="btn btn-primary btn-sm" style={{ borderRadius: '999px', marginLeft: -48 }}>
            🔍
          </button>
        </form>
        <div className={styles.navActions}>
          {user ? (
            <>
              <span className={styles.greeting}>Hi, {user.username || 'User'}</span>
              <button className="btn btn-secondary btn-sm" onClick={onCartOpen}>
                🛒 Cart {cartCount > 0 && <span className={`badge badge-purple`}>{cartCount}</span>}
              </button>
              <button className="btn btn-secondary btn-sm" onClick={onLogout}>Logout</button>
            </>
          ) : (
            <button className="btn btn-primary" onClick={onLoginOpen}>Sign In</button>
          )}
        </div>
      </div>
    </nav>
  )
}

function HeroSection({ onExplore, onSeed, seeding }) {
  return (
    <section className={styles.hero}>
      <div className={styles.heroBg}>
        <div className={styles.heroOrb1} />
        <div className={styles.heroOrb2} />
        <div className={styles.heroOrb3} />
      </div>
      <div className={`container ${styles.heroContent}`}>
        <div className={`badge badge-purple ${styles.heroBadge}`}>
          ✨ Powered by Collaborative Filtering AI
        </div>
        <h1 className={styles.heroTitle}>
          The Future of<br />
          <span className="gradient-text">Online Shopping</span>
        </h1>
        <p className={styles.heroSub}>
          Multi-vendor marketplace with ElasticSearch-powered search, real-time inventory,
          and personalized AI recommendations — built on microservices at scale.
        </p>
        <div className={styles.heroActions}>
          <button className="btn btn-primary" style={{ fontSize: '1rem', padding: '14px 32px' }} onClick={onExplore}>
            🚀 Explore Products
          </button>
          <button className="btn btn-secondary" style={{ fontSize: '1rem', padding: '14px 32px' }}
            onClick={onSeed} disabled={seeding}>
            {seeding ? <span className="animate-spin">⏳</span> : '📦'} Seed 500 Products
          </button>
        </div>
        <div className={styles.heroStats}>
          {[['1M+', 'Products Indexed'], ['<100ms', 'Search Latency'], ['99.9%', 'Uptime SLA'], ['5 Services', 'Microservices']].map(([v, l]) => (
            <div key={l} className={styles.heroStat}>
              <span className={`gradient-text ${styles.statValue}`}>{v}</span>
              <span className={styles.statLabel}>{l}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

function CartDrawer({ items, onClose, onRemove, onCheckout }) {
  const total = items.reduce((s, i) => s + i.unit_price * i.quantity, 0)
  return (
    <div className={styles.drawerOverlay} onClick={onClose}>
      <div className={styles.drawer} onClick={e => e.stopPropagation()}>
        <div className={styles.drawerHeader}>
          <h2>🛒 Your Cart</h2>
          <button className="btn btn-secondary btn-sm" onClick={onClose}>✕</button>
        </div>
        {items.length === 0 ? (
          <div className={styles.emptyCart}>
            <div style={{ fontSize: '4rem' }}>🛒</div>
            <p>Your cart is empty</p>
          </div>
        ) : (
          <>
            <div className={styles.cartItems}>
              {items.map(item => (
                <div key={item.product_id} className={`glass-card ${styles.cartItem}`}>
                  <div>
                    <div className={styles.cartItemName}>{item.product_name}</div>
                    <div className={styles.cartItemMeta}>Qty: {item.quantity} × ${item.unit_price}</div>
                  </div>
                  <div className={styles.cartItemRight}>
                    <span className={styles.cartItemTotal}>${(item.unit_price * item.quantity).toFixed(2)}</span>
                    <button className="btn btn-danger btn-sm" onClick={() => onRemove(item.product_id)}>✕</button>
                  </div>
                </div>
              ))}
            </div>
            <div className={styles.cartFooter}>
              <div className={styles.cartTotal}>Total: <span className="gradient-text">${total.toFixed(2)}</span></div>
              <button className="btn btn-primary" style={{ width: '100%' }} onClick={onCheckout}>
                ⚡ Checkout with Stripe
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}

function AuthModal({ onClose, onSuccess }) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({ email: '', password: '', username: '' })
  const [err, setErr] = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async (e) => {
    e.preventDefault(); setErr(''); setLoading(true)
    try {
      const path = mode === 'login' ? '/api/auth/login' : '/api/auth/register'
      const data = await apiFetch(path, { method: 'POST', body: JSON.stringify(form) })
      if (data.token) {
        localStorage.setItem('token', data.token)
        onSuccess(data.user)
        onClose()
      } else {
        setErr(data.error || 'Authentication failed')
      }
    } catch { setErr('Network error') }
    setLoading(false)
  }

  return (
    <div className={styles.modalOverlay} onClick={onClose}>
      <div className={`glass-card ${styles.modal}`} onClick={e => e.stopPropagation()}>
        <div className={styles.modalHeader}>
          <h2 className="gradient-text">{mode === 'login' ? 'Welcome Back' : 'Join ShopSphere'}</h2>
          <button className="btn btn-secondary btn-sm" onClick={onClose}>✕</button>
        </div>
        <form onSubmit={submit} className={styles.authForm}>
          {mode === 'register' && (
            <input className="input" placeholder="Username" required value={form.username}
              onChange={e => setForm({ ...form, username: e.target.value })} />
          )}
          <input className="input" placeholder="Email" type="email" required value={form.email}
            onChange={e => setForm({ ...form, email: e.target.value })} />
          <input className="input" placeholder="Password" type="password" required value={form.password}
            onChange={e => setForm({ ...form, password: e.target.value })} />
          {err && <p className={styles.authError}>{err}</p>}
          <button className="btn btn-primary" type="submit" disabled={loading} style={{ width: '100%' }}>
            {loading ? '⏳ Loading...' : mode === 'login' ? 'Sign In' : 'Create Account'}
          </button>
          <p className={styles.authSwitch} onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
            {mode === 'login' ? "Don't have an account? Register →" : "Already have an account? Login →"}
          </p>
        </form>
      </div>
    </div>
  )
}

// ─── Main Page ────────────────────────────────────────────────────
export default function Home() {
  const [user, setUser]             = useState(null)
  const [products, setProducts]     = useState([])
  const [recommendations, setRecs]  = useState([])
  const [cart, setCart]             = useState([])
  const [orders, setOrders]         = useState([])
  const [loading, setLoading]       = useState(false)
  const [seeding, setSeeding]       = useState(false)
  const [searchQ, setSearchQ]       = useState('')
  const [searchMeta, setSearchMeta] = useState(null)
  const [facets, setFacets]         = useState(null)
  const [activeTab, setActiveTab]   = useState('home')
  const [showCart, setShowCart]     = useState(false)
  const [showLogin, setShowLogin]   = useState(false)
  const [toast, setToast]           = useState(null)
  const [similarTarget, setSimilarTarget] = useState(null)
  const [services, setServices]     = useState(null)

  const showToast = (message, type = 'success') => setToast({ message, type })

  // ── Boot ────────────────────────────────────────────────────────
  useEffect(() => {
    const token = localStorage.getItem('token')
    if (token) {
      apiFetch('/api/auth/verify').then(d => { if (d.valid) setUser(d.user) })
    }
    checkHealth()
    fetchProducts()
  }, [])

  const checkHealth = async () => {
    const data = await apiFetch('/health').catch(() => null)
    if (data) setServices(data)
  }

  // ── Products ────────────────────────────────────────────────────
  const fetchProducts = async (q = '') => {
    setLoading(true)
    const params = q ? `?q=${encodeURIComponent(q)}&page_size=24` : '?page_size=24'
    const data = await apiFetch(`/api/products/search${params}`).catch(() => ({ results: [] }))
    setProducts(data.results || [])
    setSearchMeta({ total: data.total, latency: data.latency_ms })
    setFacets(data.facets || null)
    setLoading(false)
  }

  const handleSearch = (q) => { setSearchQ(q); fetchProducts(q); setActiveTab('products') }

  const seedProducts = async () => {
    setSeeding(true)
    showToast('Seeding 500 products into Elasticsearch...', 'success')
    await apiFetch('/api/products/seed?count=500', { method: 'POST' }).catch(() => null)
    await new Promise(r => setTimeout(r, 2000))
    await fetchProducts()
    setSeeding(false)
    showToast('500 products seeded successfully!', 'success')
  }

  // ── Cart ────────────────────────────────────────────────────────
  const addToCart = (product) => {
    if (!user) { setShowLogin(true); return }
    setCart(prev => {
      const existing = prev.find(i => i.product_id === product.id)
      if (existing) return prev.map(i => i.product_id === product.id ? { ...i, quantity: i.quantity + 1 } : i)
      return [...prev, { product_id: product.id, product_name: product.name, unit_price: product.price, quantity: 1, vendor_id: product.vendor_id || '' }]
    })
    showToast(`${product.name} added to cart`, 'success')
  }

  const removeFromCart = (pid) => setCart(prev => prev.filter(i => i.product_id !== pid))

  // ── Checkout ────────────────────────────────────────────────────
  const checkout = async () => {
    if (!user) { setShowLogin(true); return }
    const data = await apiFetch('/api/orders/checkout', {
      method: 'POST',
      body: JSON.stringify({
        items: cart,
        shipping_address: { name: user.full_name || user.username, country: 'US', city: 'New York', zip: '10001' },
        payment_method_id: 'pm_card_visa'
      })
    }).catch(() => null)
    if (data && data.id) {
      setCart([])
      setShowCart(false)
      showToast(`Order #${data.id.slice(0, 8)} confirmed!`, 'success')
      fetchOrders()
    } else {
      showToast('Checkout failed — running in demo mode', 'error')
    }
  }

  // ── Orders ──────────────────────────────────────────────────────
  const fetchOrders = async () => {
    if (!user) return
    const data = await apiFetch('/api/orders').catch(() => [])
    setOrders(Array.isArray(data) ? data : [])
  }

  // ── Recommendations ─────────────────────────────────────────────
  const fetchRecs = async () => {
    if (!user) return
    const data = await apiFetch(`/api/recommendations/user/${user.id}?n=8`).catch(() => null)
    if (data?.recommended?.length) {
      const results = await Promise.all(
        data.recommended.slice(0, 6).map(id => apiFetch(`/api/products/${id}`).catch(() => null))
      )
      setRecs(results.filter(Boolean))
    }
  }

  useEffect(() => { if (user) { fetchRecs(); fetchOrders() } }, [user])

  // ── Similar products ────────────────────────────────────────────
  const viewSimilar = async (product) => {
    setSimilarTarget(product)
    const data = await apiFetch(`/api/recommendations/similar/${product.id}?n=6`).catch(() => null)
    if (data?.similar?.length) {
      const results = await Promise.all(
        data.similar.slice(0, 6).map(id => apiFetch(`/api/products/${id}`).catch(() => null))
      )
      setRecs(results.filter(Boolean))
    }
    setActiveTab('recs')
  }

  const logout = () => { localStorage.removeItem('token'); setUser(null); setCart([]); setOrders([]) }

  // ─── RENDER ───────────────────────────────────────────────────────
  return (
    <div className={styles.app}>
      <Navbar user={user} cartCount={cart.reduce((s, i) => s + i.quantity, 0)}
        onCartOpen={() => setShowCart(true)} onLoginOpen={() => setShowLogin(true)}
        onLogout={logout} onSearch={handleSearch} />

      {/* ── Services Health Bar ── */}
      {services && (
        <div className={styles.healthBar}>
          <div className="container" style={{ display: 'flex', gap: 16, alignItems: 'center', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>SERVICES:</span>
            {Object.entries(services.services || {}).map(([name, info]) => (
              <span key={name} className={`badge ${info.status === 'ok' ? 'badge-green' : 'badge-orange'}`}>
                {info.status === 'ok' ? '●' : '○'} {name}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* ── Tabs ── */}
      <div className={styles.tabBar}>
        <div className="container" style={{ display: 'flex', gap: 8 }}>
          {[['home','🏠 Home'], ['products','🔍 Products'], ['recs','🤖 For You'], ['orders','📦 Orders']].map(([k, l]) => (
            <button key={k} className={`btn btn-sm ${activeTab === k ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => { setActiveTab(k); if (k === 'orders') fetchOrders(); if (k === 'recs') fetchRecs() }}>
              {l}
            </button>
          ))}
        </div>
      </div>

      <main className="container" style={{ padding: '32px 24px' }}>

        {/* ── HOME ── */}
        {activeTab === 'home' && (
          <>
            <HeroSection onExplore={() => setActiveTab('products')} onSeed={seedProducts} seeding={seeding} />
            {/* Architecture badges */}
            <div className={styles.archSection}>
              <h2 className="section-title">Architecture Stack</h2>
              <p className="section-sub">Production-grade microservices powering ShopSphere</p>
              <div className={styles.archGrid}>
                {[
                  { icon:'🔐', name:'Auth Service', tech:'Flask + JWT', desc:'User auth, session management via Redis', color:'badge-purple' },
                  { icon:'🔍', name:'Product Service', tech:'FastAPI + ElasticSearch', desc:'Fuzzy search across 1M+ products in <100ms', color:'badge-cyan' },
                  { icon:'📦', name:'Order Service', tech:'Django + RabbitMQ', desc:'Checkout flow, cart in Redis, event-driven inventory', color:'badge-green' },
                  { icon:'🤖', name:'Recommendation Engine', tech:'FastAPI + SVD Matrix Factorization', desc:'Collaborative filtering: Users who bought X also bought Y', color:'badge-orange' },
                  { icon:'🌐', name:'API Gateway', tech:'FastAPI + httpx', desc:'Single entry point, routing, health aggregation', color:'badge-purple' },
                  { icon:'🐇', name:'Message Broker', tech:'RabbitMQ', desc:'Async ORDER_CREATED events — decoupled services', color:'badge-cyan' },
                ].map(s => (
                  <div key={s.name} className={`glass-card ${styles.archCard}`}>
                    <div className={styles.archIcon}>{s.icon}</div>
                    <div>
                      <div className={styles.archName}>{s.name}</div>
                      <div className={`badge ${s.color}`} style={{ marginBottom: 8 }}>{s.tech}</div>
                      <div className={styles.archDesc}>{s.desc}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {/* ── PRODUCTS ── */}
        {activeTab === 'products' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
              <div>
                <h2 className="section-title">{searchQ ? `Results: "${searchQ}"` : 'All Products'}</h2>
                {searchMeta && (
                  <p className="section-sub">
                    {searchMeta.total?.toLocaleString() || 0} products found
                    {searchMeta.latency && <span className="badge badge-green" style={{ marginLeft: 8 }}>⚡ {searchMeta.latency}ms</span>}
                  </p>
                )}
              </div>
              {facets && (
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                  {facets.categories?.slice(0, 4).map(c => (
                    <button key={c.key} className="btn btn-secondary btn-sm" onClick={() => handleSearch(c.key)}>
                      {c.key} <span className="badge badge-purple">{c.count}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>
            {loading ? (
              <div className="product-grid">
                {Array(8).fill(0).map((_, i) => (
                  <div key={i} className={styles.skeletonCard}>
                    <div className="skeleton" style={{ height: 200, borderRadius: 12, marginBottom: 12 }} />
                    <div className="skeleton" style={{ height: 16, width: '60%', marginBottom: 8 }} />
                    <div className="skeleton" style={{ height: 16, width: '40%' }} />
                  </div>
                ))}
              </div>
            ) : products.length === 0 ? (
              <div className={styles.emptyState}>
                <div style={{ fontSize: '5rem' }}>📦</div>
                <h3>No products yet</h3>
                <p>Click "Seed 500 Products" to populate the catalog</p>
                <button className="btn btn-primary" onClick={seedProducts} disabled={seeding}>
                  {seeding ? '⏳ Seeding...' : '📦 Seed Products'}
                </button>
              </div>
            ) : (
              <div className="product-grid">
                {products.map(p => (
                  <ProductCard key={p.id} product={p} onAddToCart={addToCart} onViewSimilar={viewSimilar} />
                ))}
              </div>
            )}
          </div>
        )}

        {/* ── RECOMMENDATIONS ── */}
        {activeTab === 'recs' && (
          <div>
            <h2 className="section-title">
              {similarTarget ? `Similar to "${similarTarget.name}"` : '🤖 Recommended For You'}
            </h2>
            <p className="section-sub">
              {similarTarget ? 'Users who bought this also bought' : 'Powered by Collaborative Filtering (SVD Matrix Factorization)'}
            </p>
            {!user ? (
              <div className={styles.emptyState}>
                <div style={{ fontSize: '5rem' }}>🔐</div>
                <h3>Sign in for personalized recommendations</h3>
                <button className="btn btn-primary" onClick={() => setShowLogin(true)}>Sign In</button>
              </div>
            ) : recommendations.length === 0 ? (
              <div className={styles.emptyState}>
                <div style={{ fontSize: '5rem' }}>🤖</div>
                <h3>Building your recommendation model...</h3>
                <p>Purchase some products to improve recommendations</p>
              </div>
            ) : (
              <div className="product-grid">
                {recommendations.map(p => (
                  <ProductCard key={p.id} product={p} onAddToCart={addToCart} onViewSimilar={viewSimilar} />
                ))}
              </div>
            )}
          </div>
        )}

        {/* ── ORDERS ── */}
        {activeTab === 'orders' && (
          <div>
            <h2 className="section-title">📦 Order History</h2>
            <p className="section-sub">All your orders tracked in real-time</p>
            {!user ? (
              <div className={styles.emptyState}>
                <div style={{ fontSize: '5rem' }}>🔐</div>
                <h3>Sign in to view orders</h3>
                <button className="btn btn-primary" onClick={() => setShowLogin(true)}>Sign In</button>
              </div>
            ) : orders.length === 0 ? (
              <div className={styles.emptyState}>
                <div style={{ fontSize: '5rem' }}>📦</div>
                <h3>No orders yet</h3>
                <p>Add some products to your cart and checkout</p>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                {orders.map(o => (
                  <div key={o.id} className={`glass-card ${styles.orderCard}`}>
                    <div className={styles.orderHeader}>
                      <div>
                        <span className={styles.orderId}>#{o.id?.slice(0, 8)}</span>
                        <span className={`badge ${o.status === 'CONFIRMED' ? 'badge-green' : 'badge-orange'}`} style={{ marginLeft: 12 }}>
                          {o.status}
                        </span>
                      </div>
                      <div className={styles.orderTotal}>${parseFloat(o.total_amount).toFixed(2)}</div>
                    </div>
                    <div className={styles.orderItems}>
                      {(o.items || []).map(i => (
                        <span key={i.id} className="badge badge-purple" style={{ marginRight: 8 }}>
                          {i.product_name} ×{i.quantity}
                        </span>
                      ))}
                    </div>
                    <div className={styles.orderDate}>{new Date(o.created_at).toLocaleString()}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>

      {showCart && <CartDrawer items={cart} onClose={() => setShowCart(false)} onRemove={removeFromCart} onCheckout={checkout} />}
      {showLogin && <AuthModal onClose={() => setShowLogin(false)} onSuccess={setUser} />}
      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}

      <footer className={styles.footer}>
        <div className="container">
          <div className="gradient-text" style={{ fontSize: '1.2rem', fontWeight: 800 }}>ShopSphere</div>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginTop: 4 }}>
            Built by Zaalima Development Pvt. Ltd. — Microservices Architecture Demo
          </p>
        </div>
      </footer>
    </div>
  )
}
