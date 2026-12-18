import express from "express";

const router = express.Router();

const PLACEMENTS = new Set([
  "top-leaderboard",
  "sidebar-rectangle",
  "in-feed-native",
  "mall-takeover"
]);

const HOUSE = {
  id: 0,
  title: "Advertise on Ubernie",
  image_url: "/ads/house-ad.svg",
  link_url: "/advertise.html",
  cta: "Enquire about advertising",
  is_house: true
};

function validText(value, max = 160) {
  return typeof value === "string" &&
    value.trim().length > 0 &&
    value.trim().length <= max;
}

function validDate(value) {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return false;
  }
  const date = new Date(`${value}T00:00:00Z`);
  return !Number.isNaN(date.getTime()) &&
    date.toISOString().slice(0, 10) === value;
}

function safeUrl(value, allowRelative = true) {
  if (!validText(value, 2048)) return false;

  try {
    if (allowRelative && value.startsWith("/") && !value.startsWith("//")) {
      return !value.includes("\\") && !/[\u0000-\u001f]/.test(value);
    }

    const url = new URL(value);
    return url.protocol === "https:" &&
      !url.username &&
      !url.password;
  } catch {
    return false;
  }
}

function adminAuthorized(req, res, adminKey) {
  if (!adminKey || typeof req.headers["x-admin-key"] !== "string" ||
      req.headers["x-admin-key"] !== adminKey) {
    res.status(401).json({ error: "unauthorized" });
    return false;
  }
  return true;
}

function database(req) {
  return req.app.locals.db;
}

router.get("/api/ads", (req, res) => {
  const db = database(req);
  const { placement, category = "all", mall = "" } = req.query;

  if (!db || !PLACEMENTS.has(placement) ||
      !validText(category, 80) || typeof mall !== "string" || mall.length > 100) {
    return res.json(HOUSE);
  }

  db.get(
    `SELECT id,title,image_url,link_url,cta,placement,category,mall
       FROM banners
      WHERE placement=? AND status='active'
        AND (category=? OR category='all')
        AND (mall=? OR mall='' OR mall IS NULL)
        AND start_date IS NOT NULL AND end_date IS NOT NULL
        AND date('now') BETWEEN start_date AND end_date
      ORDER BY CASE WHEN category=? THEN 0 ELSE 1 END,
               priority DESC, id DESC
      LIMIT 1`,
    [placement, category, mall, category],
    (err, row) => {
      if (err || !row ||
          !safeUrl(row.image_url) || !safeUrl(row.link_url) ||
          !validText(row.title, 160) || !PLACEMENTS.has(row.placement)) {
        return res.json(HOUSE);
      }
      return res.json({
        id: row.id,
        title: row.title,
        image_url: row.image_url,
        link_url: row.link_url,
        cta: validText(row.cta, 80) ? row.cta : "Learn more",
        is_house: false
      });
    }
  );
});

function recordEvent(req, res, column) {
  const db = database(req);
  const id = Number(req.params.id);

  if (!db || !Number.isSafeInteger(id) || id <= 0) {
    return res.status(400).json({ error: "invalid_ad_id" });
  }

  // These are aggregate browser events, not verified unique people or views.
  db.run(
    `UPDATE banners
        SET ${column}=${column}+1
      WHERE id=? AND status='active'
        AND start_date IS NOT NULL AND end_date IS NOT NULL
        AND date('now') BETWEEN start_date AND end_date`,
    [id],
    function (err) {
      if (err) return res.status(500).json({ error: "event_recording_failed" });
      if (!this || this.changes !== 1) {
        return res.status(404).json({ error: "active_ad_not_found" });
      }
      return res.json({ ok: true, recorded: true });
    }
  );
}

router.post("/api/ads/impression/:id", (req, res) =>
  recordEvent(req, res, "impressions")
);

router.post("/api/ads/click/:id", (req, res) =>
  recordEvent(req, res, "clicks")
);

router.get("/api/ads/admin", (req, res) => {
  const adminKey = process.env.ADMIN_KEY;
  if (!adminAuthorized(req, res, adminKey)) return;

  const db = database(req);
  if (!db) return res.status(503).json({ error: "database_unavailable" });

  db.all(
    "SELECT * FROM banners ORDER BY created_at DESC",
    [],
    (err, rows) => {
      if (err) return res.status(500).json({ error: "ad_listing_failed" });
      return res.json(rows || []);
    }
  );
});

router.post("/api/ads/admin", (req, res) => {
  const adminKey = process.env.ADMIN_KEY;
  if (!adminAuthorized(req, res, adminKey)) return;

  const db = database(req);
  if (!db) return res.status(503).json({ error: "database_unavailable" });

  const b = req.body || {};
  const title = typeof b.title === "string" ? b.title.trim() : "";
  const advertiser = typeof b.advertiser_name === "string"
    ? b.advertiser_name.trim() : "";
  const placement = b.placement;
  const imageUrl = b.image_url;
  const linkUrl = b.link_url;
  const category = b.category === undefined ? "all" : b.category;
  const mall = b.mall === undefined ? "" : b.mall;
  const cta = b.cta === undefined ? "Learn more" : b.cta;
  const startDate = b.start_date;
  const endDate = b.end_date;
  const price = b.price_monthly === undefined ? 0 : b.price_monthly;
  const priority = b.priority === undefined ? 0 : b.priority;

  if (!validText(title, 160) ||
      !validText(advertiser, 160) ||
      !PLACEMENTS.has(placement) ||
      !safeUrl(imageUrl) ||
      !safeUrl(linkUrl) ||
      !validText(category, 80) ||
      (mall !== "" && !validText(mall, 100)) ||
      !validText(cta, 80) ||
      !validDate(startDate) ||
      !validDate(endDate) ||
      endDate < startDate ||
      !Number.isSafeInteger(price) || price < 0 ||
      !Number.isSafeInteger(priority) || priority < 0 || priority > 1000 ||
      (b.advertiser_phone !== undefined &&
       (typeof b.advertiser_phone !== "string" || b.advertiser_phone.length > 40))) {
    return res.status(400).json({ error: "invalid_ad_payload" });
  }

  // No payment verification exists yet. New campaigns cannot be activated here.
  if (b.status !== undefined && !["pending", "draft"].includes(b.status)) {
    return res.status(400).json({
      error: "campaign_activation_requires_verified_payment_workflow"
    });
  }

  db.run(
    `INSERT INTO banners
      (title,advertiser_name,advertiser_phone,image_url,link_url,cta,
       placement,category,mall,status,start_date,end_date,price_monthly,priority)
     VALUES(?,?,?,?,?,?,?,?,?,'pending',?,?,?,?)`,
    [
      title, advertiser,
      b.advertiser_phone || "",
      imageUrl, linkUrl, cta, placement, category, mall,
      startDate, endDate, price, priority
    ],
    function (err) {
      if (err) return res.status(500).json({ error: "ad_creation_failed" });
      return res.status(201).json({
        ok: true,
        id: this.lastID,
        status: "pending",
        payment_verified: false
      });
    }
  );
});

export default router;
