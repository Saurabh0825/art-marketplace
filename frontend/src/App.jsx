
import React, { useEffect, useState } from 'react'

const API = '/api/'

function useUser() {
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('user')||'null'))
  return [user, setUser]
}

function Nav({user, onNav, onLogout}){
  return (
    <div className="nav">
      <strong>🖼️ Art Shop</strong>
      <button onClick={()=>onNav('gallery')}>Gallery</button>
      <button onClick={()=>onNav('cart')}>Cart</button>
      <button onClick={()=>onNav('orders')}>My Orders</button>
      {user && user.is_staff && <button onClick={()=>onNav('admin')}>Admin Dashboard</button>}
      <div style={{marginLeft:'auto'}}>
        {user ? (<><span style={{marginRight:8}}>Hello, {user.username}</span><button onClick={onLogout}>Logout</button></>) : <button onClick={()=>onNav('login')}>Login</button>}
      </div>
    </div>
  )
}

async function api(path, opts={}){
  const res = await fetch(API + path, opts)
  if(!res.ok) {
    const txt = await res.text()
    throw new Error(txt || 'Request failed')
  }
  const ct = res.headers.get('content-type') || ''
  return ct.includes('application/json') ? res.json() : res.text()
}

function Login({onLoggedIn}){
  const [isReg,setIsReg] = useState(false)
  const [u,setU] = useState('demo')
  const [p,setP] = useState('demo123')
  const [e,setE] = useState('')
  const [err,setErr] = useState('')
  async function submit(ev){
    ev.preventDefault(); setErr('')
    try{
      if(isReg){
        await api('auth/register/', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username:u,email:e,password:p}) })
      }
      const data = await api('auth/login/', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username:u,password:p}) })
      localStorage.setItem('token', data.access)
      localStorage.setItem('user', JSON.stringify(data.user))
      onLoggedIn(data.user)
    }catch(ex){ setErr(ex.message) }
  }
  return (
    <div className="container" style={{maxWidth:420}}>
      <h2>{isReg?'Create account':'Login'}</h2>
      {err && <div style={{background:'#fee', padding:8, marginBottom:8}}>{err}</div>}
      <form onSubmit={submit}>
        <div style={{display:'grid', gap:8}}>
          <input placeholder="Username" value={u} onChange={e=>setU(e.target.value)} required/>
          {isReg && <input placeholder="Email" value={e} onChange={ev=>setE(ev.target.value)}/>}
          <input type="password" placeholder="Password" value={p} onChange={ev=>setP(ev.target.value)} required/>
          <button type="submit">{isReg?'Sign up & Login':'Login'}</button>
        </div>
      </form>
      <div style={{marginTop:8}}><button onClick={()=>setIsReg(r=>!r)}>{isReg?'Have an account? Login':'No account? Register'}</button></div>
    </div>
  )
}

function Gallery({onAdd, refresh}){
  const [items, setItems] = useState([])
  useEffect(()=>{ api('artworks/').then(setItems).catch(()=>{}) }, [refresh])
  return (
    <div className="container">
      <div className="grid">
        {items.map(a => (
          <div className="card" key={a.id}>
            <div className="thumb">{a.image ? <img src={a.image} alt={a.title} style={{maxWidth:'100%',maxHeight:'100%'}}/> : <span>No Image</span>}</div>
            <div style={{padding:12}}>
              <div style={{fontWeight:600}}>{a.title}</div>
              <div style={{opacity:.75, minHeight:40}}>{a.description}</div>
              <div style={{display:'flex', justifyContent:'space-between', alignItems:'center', marginTop:8}}>
                <span>₹ {a.price}</span>
                <button onClick={()=>onAdd(a.id)}>Add</button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

function Cart({onCheckoutComplete}){
  const [items, setItems] = useState([])
  async function load(){ try{ const data = await api('cart/', { headers: {'Authorization': 'Bearer ' + localStorage.getItem('token') } }); setItems(data) }catch(e){} }
  useEffect(()=>{ load() }, [])
  async function removeItem(id){ await api('cart/'+id+'/', { method:'DELETE', headers: {'Authorization': 'Bearer ' + localStorage.getItem('token') } }); load() }
  async function checkout(){
    const payload = items.map(it=>({ artwork_id: it.artwork.id, quantity: it.quantity }))
    try{
      const order = await api('orders/', { method:'POST', headers: {'Content-Type':'application/json','Authorization': 'Bearer ' + localStorage.getItem('token') }, body: JSON.stringify({ items: payload }) })
      alert('Order placed! id: ' + order.id)
      setItems([])
      onCheckoutComplete && onCheckoutComplete()
    }catch(e){ alert('Checkout failed: ' + e.message) }
  }
  const total = items.reduce((s,it)=> s + Number(it.artwork?.price||0)*it.quantity, 0)
  return (
    <div className="container">
      <h2>Your Cart</h2>
      {!items.length && <div>No items yet.</div>}
      {items.map(it => (
        <div key={it.id} style={{display:'grid', gridTemplateColumns:'80px 1fr auto', gap:12, alignItems:'center', padding:'8px 0', borderBottom:'1px solid #eee'}}>
          <div className="thumb" style={{height:60,width:80}}>{it.artwork?.image ? <img src={it.artwork.image} style={{maxHeight:'100%',maxWidth:'100%'}}/> : '—'}</div>
          <div><div style={{fontWeight:600}}>{it.artwork?.title}</div><div>Qty: {it.quantity}</div></div>
          <div style={{textAlign:'right'}}><div>₹ {Number(it.artwork?.price||0) * it.quantity}</div><button style={{marginTop:8}} onClick={()=>removeItem(it.id)}>Remove</button></div>
        </div>
      ))}
      <div style={{textAlign:'right', marginTop:12, fontWeight:700}}>Total: ₹ {total.toFixed(2)}</div>
      <div style={{textAlign:'right', marginTop:8}}><button disabled={!items.length} onClick={checkout}>Checkout</button></div>
    </div>
  )
}

function Orders(){ 
  const [orders, setOrders] = useState([])
  useEffect(()=>{ api('orders/list/', { headers: {'Authorization': 'Bearer ' + localStorage.getItem('token') } }).then(setOrders).catch(()=>{}) }, [])
  return (
    <div className="container">
      <h2>My Orders</h2>
      {!orders.length && <div>No orders yet.</div>}
      {orders.map(o => (
        <div key={o.id} style={{border:'1px solid #eee', padding:12, marginBottom:8}}>
          <div><strong>Order #{o.id}</strong> — {new Date(o.created_at).toLocaleString()}</div>
          <div>Status: {o.status ? o.status.name : '—'}</div>
          <div>Total: ₹ {o.total}</div>
          <div style={{paddingTop:8}}>{o.items.map(it => <div key={it.id}>{it.artwork ? it.artwork.title : 'Deleted'} — Qty: {it.quantity} — ₹ {it.price}</div>)}</div>
        </div>
      ))}
    </div>
  )
}

function AdminDashboard(){
  const [arts, setArts] = useState([])
  const [orders, setOrders] = useState([])
  const [statuses, setStatuses] = useState([])

  async function load(){
    const token = localStorage.getItem('token')
    try{
      const a = await api('admin/artworks/');
      setArts(a)
      const o = await api('admin/orders/');
      setOrders(o)
      const s = await api('admin/statuses/');
      setStatuses(s)
    }catch(e){ console.error(e) }
  }
  useEffect(()=>{ load() }, [])

  async function delArt(id){
    const token = localStorage.getItem('token')
    if(!confirm('Delete artwork?')) return
    await fetch(API + 'admin/artworks/'+id+'/', { method:'DELETE', headers: {'Authorization':'Bearer '+token} })
    load()
  }

  async function updateStatus(orderId, statusId){
    const token = localStorage.getItem('token')
    await fetch(API + 'admin/orders/'+orderId+'/status/', { method:'PATCH', headers: {'Content-Type':'application/json','Authorization':'Bearer '+token}, body: JSON.stringify({ status_id: statusId }) })
    load()
  }

  return (
    <div className="container">
      <h2>Admin Dashboard</h2>
      <h3>Artworks</h3>
      <div className="grid">{arts.map(a=>(<div className="card" key={a.id}><div className="thumb">{a.image ? <img src={a.image} style={{maxWidth:'100%',maxHeight:'100%'}}/> : '—'}</div><div style={{padding:12}}><div style={{fontWeight:600}}>{a.title}</div><div>₹ {a.price}</div><div style={{marginTop:8}}><button onClick={()=>delArt(a.id)}>Delete</button></div></div></div>))}</div>
      <h3 style={{marginTop:24}}>Orders</h3>
      {orders.map(o=>(<div key={o.id} style={{border:'1px solid #eee', padding:12, marginBottom:8}}><div><strong>Order #{o.id}</strong> — {o.created_at}</div><div>Buyer: {o.user ? o.user.username : '—'}</div><div>Total: ₹ {o.total}</div><div>Status: {o.status ? o.status.name : '—'}</div><div style={{marginTop:8}}>Change status: <select defaultValue={o.status?o.status.id:''} onChange={e=>updateStatus(o.id, e.target.value)}>{statuses.map(s=>(<option key={s.id} value={s.id}>{s.name}</option>))}</select></div></div>))}
    </div>
  )
}

export default function App(){
  const [user, setUser] = useUser()
  const [page, setPage] = useState('gallery')
  const [refresh, setRefresh] = useState(0)

  function logout(){ localStorage.removeItem('token'); localStorage.removeItem('user'); setUser(null) }

  async function addToCart(id){ try{ await api('cart/', { method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+localStorage.getItem('token')}, body: JSON.stringify({ artwork_id: id, quantity: 1 }) }); alert('Added to cart') }catch(e){ alert('Please login'); setPage('login') } }

  return (
    <div>
      <Nav user={user} onNav={setPage} onLogout={logout} />
      {(!user && page==='login') ? <Login onLoggedIn={(u)=>{ localStorage.setItem('user', JSON.stringify(u)); setUser(u); setPage('gallery'); }} /> : null}
      {page==='gallery' && <Gallery onAdd={addToCart} refresh={refresh} />}
      {page==='cart' && <Cart onCheckoutComplete={()=>setRefresh(r=>r+1)} />}
      {page==='orders' && <Orders />}
      {page==='admin' && <AdminDashboard />}
      {!user && page!=='login' && <div className="container"><button onClick={()=>setPage('login')}>Login to purchase</button></div>}
    </div>
  )
}
