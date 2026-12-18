import test from "node:test";
import assert from "node:assert/strict";
import express from "express";
import http from "node:http";
import sqlite3 from "sqlite3";
import adsRouter from "../ads.js";

const schema = `
CREATE TABLE banners (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  advertiser_name TEXT NOT NULL,
  advertiser_phone TEXT,
  image_url TEXT NOT NULL,
  link_url TEXT NOT NULL,
  cta TEXT DEFAULT 'Shop Now',
  placement TEXT NOT NULL,
  category TEXT DEFAULT 'all',
  mall TEXT DEFAULT '',
  status TEXT DEFAULT 'active',
  start_date DATE,
  end_date DATE,
  price_monthly INTEGER,
  priority INTEGER DEFAULT 0,
  impressions INTEGER DEFAULT 0,
  clicks INTEGER DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
`;

test("campaign creation persists pending status in real SQLite schema", async () => {
  const previous = process.env.ADMIN_KEY;
  process.env.ADMIN_KEY = "sqlite-test-secret";

  const db = new sqlite3.Database(":memory:");

  try {
    await new Promise((resolve, reject) =>
      db.exec(schema, err => err ? reject(err) : resolve())
    );

    const app = express();
    app.use(express.json());
    app.locals.db = db;
    app.use(adsRouter);

    const server = http.createServer(app);
    await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));

    try {
      const address = server.address();
      const response = await fetch(
        `http://127.0.0.1:${address.port}/api/ads/admin`,
        {
          method: "POST",
          headers: {
            "content-type": "application/json",
            "x-admin-key": "sqlite-test-secret"
          },
          body: JSON.stringify({
            title: "SQLite integration campaign",
            advertiser_name: "Test Advertiser",
            advertiser_phone: "0712345678",
            image_url: "/ads/test.svg",
            link_url: "https://example.com/",
            cta: "Visit",
            placement: "top-leaderboard",
            category: "food",
            mall: "",
            start_date: "2026-12-18",
            end_date: "2027-01-18",
            price_monthly: 1500,
            priority: 10
          })
        }
      );

      const body = await response.json();
      assert.equal(response.status, 201);
      assert.equal(body.status, "pending");
      assert.equal(body.payment_verified, false);
      assert.ok(Number.isInteger(body.id));

      const row = await new Promise((resolve, reject) => {
        db.get(
          "SELECT * FROM banners WHERE id=?",
          [body.id],
          (err, result) => err ? reject(err) : resolve(result)
        );
      });

      assert.ok(row);
      assert.equal(row.title, "SQLite integration campaign");
      assert.equal(row.advertiser_name, "Test Advertiser");
      assert.equal(row.price_monthly, 1500);
      assert.equal(row.status, "pending");
      assert.equal(row.impressions, 0);
      assert.equal(row.clicks, 0);

      // Create an active campaign with private advertiser data.
      const today = new Date().toISOString().slice(0, 10);
      const end = new Date(Date.now() + 30 * 86400000)
        .toISOString().slice(0, 10);

      const activeId = await new Promise((resolve, reject) => {
        db.run(
          `INSERT INTO banners
            (title,advertiser_name,advertiser_phone,image_url,link_url,
             placement,category,status,start_date,end_date)
           VALUES(?,?,?,?,?,?,?,?,?,?)`,
          [
            "Public privacy test",
            "Private Advertiser",
            "0712345678",
            "/ads/public.svg",
            "https://example.com/",
            "top-leaderboard",
            "food",
            "active",
            today,
            end
          ],
          function (err) {
            if (err) reject(err);
            else resolve(this.lastID);
          }
        );
      });

      const publicResponse = await fetch(
        `http://127.0.0.1:${address.port}/api/ads?placement=top-leaderboard&category=food`
      );
      assert.equal(publicResponse.status, 200);

      const publicAd = await publicResponse.json();
      assert.equal(publicAd.id, activeId);
      assert.equal(publicAd.title, "Public privacy test");
      assert.equal("advertiser_phone" in publicAd, false);
      assert.equal("advertiser_name" in publicAd, false);
      assert.equal("priority" in publicAd, false);
      assert.equal("category" in publicAd, false);

      for (const event of ["impression", "click"]) {
        const eventResponse = await fetch(
          `http://127.0.0.1:${address.port}/api/ads/${event}/${activeId}`,
          { method: "POST" }
        );
        assert.equal(eventResponse.status, 200);
        assert.equal((await eventResponse.json()).recorded, true);
      }

      const tracked = await new Promise((resolve, reject) => {
        db.get(
          "SELECT impressions, clicks FROM banners WHERE id=?",
          [activeId],
          (err, result) => err ? reject(err) : resolve(result)
        );
      });

      assert.equal(tracked.impressions, 1);
      assert.equal(tracked.clicks, 1);
    } finally {
      await new Promise(resolve => server.close(resolve));
    }
  } finally {
    await new Promise(resolve => db.close(resolve));
    if (previous === undefined) delete process.env.ADMIN_KEY;
    else process.env.ADMIN_KEY = previous;
  }
});
