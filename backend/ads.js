import express from 'express';
import { timingSafeEqual } from 'node:crypto';

const router = express.Router();
const HOUSE = {id:0,title:'Advertise Here - Reach SA Shoppers',image_url:'/ads/house-ad.svg',link_url:'/advertise.html',cta:'Book This Slot - R1,500/mo',is_house:true};

// Fail closed: an unset ADMIN_KEY must never turn off authentication.
function adminOnly(req, res, next) {
  const expected = process.env.ADMIN_KEY;
  const supplied = req.get('x-admin-key');

  if (typeof expected !== 'string' || expected.length === 0) {
    return res.status(503).json({error:'admin authentication is not configured'});
  }
  if (typeof supplied !== 'string' || supplied.length === 0) {
    return res.status(401).json({error:'unauthorized'});
  }

  const expectedBuffer = Buffer.from(expected, 'utf8');
  const suppliedBuffer = Buffer.from(supplied, 'utf8');
  if (expectedBuffer.length !== suppliedBuffer.length ||
      !timingSafeEqual(expectedBuffer, suppliedBuffer)) {
    return res.status(401).json({error:'unauthorized'});
  }
  return next();
}

router.get('/api/ads', (req,res)=>{
  const {placement, category='all', mall=''} = req.query;
  const db = req.app.locals.db;
  if(!db) return res.json(HOUSE);
  db.get(`SELECT * FROM banners WHERE placement=? AND status='active' AND (category=? OR category='all') AND (mall=? OR mall='' OR mall IS NULL) AND date('now') BETWEEN start_date AND end_date ORDER BY CASE WHEN category=? THEN 0 ELSE 1 END, priority DESC LIMIT 1`,
  [placement, category, mall, category], (e,row)=>{ if(e||!row) return res.json(HOUSE); res.json(row); });
});
router.post('/api/ads/impression/:id', (req,res)=>{
  const db=req.app.locals.db; if(db) db.run(`UPDATE banners SET impressions=impressions+1 WHERE id=?`,[req.params.id],()=>{});
  res.json({ok:true});
});
router.post('/api/ads/click/:id', (req,res)=>{
  const db=req.app.locals.db; if(db) db.run(`UPDATE banners SET clicks=clicks+1 WHERE id=?`,[req.params.id],()=>{});
  res.json({ok:true});
});

// Admin inventory is unavailable unless a non-empty key is configured.
router.get('/api/ads/admin', adminOnly, (req,res)=>{
  req.app.locals.db.all(`SELECT * FROM banners ORDER BY created_at DESC`,[],(e,rows)=>{
    if(e) return res.status(500).json({error:'could not load ad inventory'});
    res.json(rows||[]);
  });
});
router.post('/api/ads/admin', adminOnly, (req,res)=>{
  const b=req.body||{};
  if (!b.title || !b.advertiser_name || !b.image_url || !b.link_url || !b.placement) {
    return res.status(400).json({error:'title, advertiser_name, image_url, link_url and placement are required'});
  }
  req.app.locals.db.run(`INSERT INTO banners(title,advertiser_name,advertiser_phone,image_url,link_url,cta,placement,category,mall,status,start_date,end_date,price_monthly,priority) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)`,
  [b.title,b.advertiser_name,b.advertiser_phone||'',b.image_url,b.link_url,b.cta||'Shop Now',b.placement,b.category||'all',b.mall||'',b.status||'active',b.start_date||dateStr(-1),b.end_date||dateStr(30),b.price_monthly||0,b.priority||0],
  function(err){ if(err) return res.status(500).json({error:'could not create ad'}); res.status(201).json({ok:true,id:this.lastID}); });
  function dateStr(days){ const d=new Date(); d.setDate(d.getDate()+days); return d.toISOString().slice(0,10); }
});

export default router;
