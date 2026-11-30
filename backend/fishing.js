import sqlite3 from "sqlite3";
const db = new sqlite3.Database("ubernie.db");
db.all(`SELECT 
  COUNT(*) as total,
  SUM(CASE WHEN website IS NULL OR website='' THEN 1 ELSE 0 END) as no_website,
  SUM(CASE WHEN phone IS NULL THEN 1 ELSE 0 END) as no_phone,
  SUM(monthly_loss) as total_monthly_loss
FROM businesses`, (e,r)=>console.log("OVERALL:", r[0]));
db.all(`SELECT category, COUNT(*) as total, SUM(CASE WHEN website IS NULL OR website='' THEN 1 ELSE 0 END) as no_website, SUM(monthly_loss) as loss FROM businesses GROUP BY category ORDER BY no_website DESC LIMIT 10`, (e,r)=>{ console.log("TOP FISHING:"); console.table(r); process.exit(0); });
