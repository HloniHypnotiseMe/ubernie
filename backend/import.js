import sqlite3 from "sqlite3";
import fs from "fs";
const db = new sqlite3.Database("ubernie.db");
const data = JSON.parse(fs.readFileSync("/var/www/ubernie/listings.json","utf8"));
console.log("TOTAL IN FILE:", data.length);

// Add missing columns if not exist (safe to re-run)
db.serialize(()=>{
  db.run(`ALTER TABLE businesses ADD COLUMN website TEXT`, ()=>{});
  db.run(`ALTER TABLE businesses ADD COLUMN rating REAL`, ()=>{});
  db.run(`ALTER TABLE businesses ADD COLUMN lat REAL`, ()=>{});
  db.run(`ALTER TABLE businesses ADD COLUMN lng REAL`, ()=>{});
  db.run(`ALTER TABLE businesses ADD COLUMN province TEXT`, ()=>{});
  db.run(`ALTER TABLE businesses ADD COLUMN audit_score INT DEFAULT 0`, ()=>{});
  db.run(`ALTER TABLE businesses ADD COLUMN monthly_loss INT DEFAULT 0`, ()=>{});

  const stmt = db.prepare(`INSERT OR IGNORE INTO businesses(name,phone,category,area,address,website,rating,lat,lng,province,audit_score,monthly_loss) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)`);
  let done=0, skipped=0;
  data.forEach((b,i)=>{
    // Empty phone -> NULL (SQLite UNIQUE allows many NULLs, but NOT many "")
    const phone = (b.phone && b.phone.trim()) ? b.phone.trim() : null;
    const area = b.area || b.suburb || "";
    const audit = b.audit?.score || b.revenue_hunter?.score || 0;
    const loss = b.audit?.monthly_loss_estimate || b.revenue_hunter?.monthly_loss || 0;
    stmt.run([b.name, phone, b.category||'spaza', area, b.address||'', b.website||'', b.rating||null, b.lat||null, b.lng||null, b.province||'', audit, loss], (err)=>{
      if(err) skipped++;
      done++;
      if(done===data.length){
        console.log("DONE. Attempted:", done);
        db.get(`SELECT COUNT(*) as c FROM businesses`, (e,row)=>console.log("DB TOTAL NOW:", row.c));
        db.all(`SELECT category, COUNT(*) as c FROM businesses GROUP BY category ORDER BY c DESC`, (e,rows)=>{ console.log(rows); process.exit(0); });
      }
    });
  });
});
