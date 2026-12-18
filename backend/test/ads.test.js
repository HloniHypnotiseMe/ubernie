import test from "node:test";
import assert from "node:assert/strict";
import express from "express";
import http from "node:http";
import adsRouter from "../ads.js";

function makeDb() {
  return {
    get(sql, params, callback) {
      if (sql.includes("FROM banners")) {
        callback(null, {
          id: 7,
          title: "Test campaign",
          image_url: "/ads/test.svg",
          link_url: "https://example.com/",
          cta: "Visit",
          placement: "top-leaderboard"
        });
      } else {
        callback(new Error("unexpected query"));
      }
    },
    all(sql, params, callback) {
      callback(null, []);
    },
    run(sql, params, callback) {
      if (sql.includes("INSERT INTO banners")) {
        callback.call({ lastID: 42, changes: 1 }, null);
      } else if (sql.includes("UPDATE banners")) {
        callback.call({ changes: 1 }, null);
      } else {
        callback(new Error("unexpected query"));
      }
    }
  };
}

async function withServer(run, options = {}) {
  const app = express();
  app.use(express.json());
  app.locals.db = options.db || makeDb();
  app.use(adsRouter);

  const server = http.createServer(app);
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));

  const address = server.address();
  const base = `http://127.0.0.1:${address.port}`;

  try {
    await run(base);
  } finally {
    await new Promise(resolve => server.close(resolve));
  }
}

test("public ad endpoint returns eligible campaign", async () => {
  await withServer(async base => {
    const response = await fetch(
      `${base}/api/ads?placement=top-leaderboard&category=food`
    );
    assert.equal(response.status, 200);
    const body = await response.json();
    assert.equal(body.id, 7);
    assert.equal(body.title, "Test campaign");
  });
});

test("invalid placement receives house fallback", async () => {
  await withServer(async base => {
    const response = await fetch(`${base}/api/ads?placement=unknown`);
    assert.equal(response.status, 200);
    const body = await response.json();
    assert.equal(body.is_house, true);
    assert.equal(body.id, 0);
  });
});

test("admin listing rejects missing credentials", async () => {
  const previous = process.env.ADMIN_KEY;
  delete process.env.ADMIN_KEY;

  try {
    await withServer(async base => {
      const response = await fetch(`${base}/api/ads/admin`);
      assert.equal(response.status, 401);
    });
  } finally {
    if (previous !== undefined) process.env.ADMIN_KEY = previous;
  }
});

test("admin creation refuses activation without payment workflow", async () => {
  const previous = process.env.ADMIN_KEY;
  process.env.ADMIN_KEY = "test-secret";

  try {
    await withServer(async base => {
      const response = await fetch(`${base}/api/ads/admin`, {
        method: "POST",
        headers: {
          "content-type": "application/json",
          "x-admin-key": "test-secret"
        },
        body: JSON.stringify({
          title: "Paid campaign",
          advertiser_name: "Example Advertiser",
          image_url: "/ads/example.svg",
          link_url: "https://example.com/",
          placement: "top-leaderboard",
          start_date: "2026-12-18",
          end_date: "2027-01-18",
          status: "active"
        })
      });
      assert.equal(response.status, 400);
      assert.equal(
        (await response.json()).error,
        "campaign_activation_requires_verified_payment_workflow"
      );
    });
  } finally {
    if (previous !== undefined) process.env.ADMIN_KEY = previous;
    else delete process.env.ADMIN_KEY;
  }
});

test("admin creation rejects unsafe URLs", async () => {
  const previous = process.env.ADMIN_KEY;
  process.env.ADMIN_KEY = "test-secret";

  try {
    await withServer(async base => {
      const response = await fetch(`${base}/api/ads/admin`, {
        method: "POST",
        headers: {
          "content-type": "application/json",
          "x-admin-key": "test-secret"
        },
        body: JSON.stringify({
          title: "Unsafe campaign",
          advertiser_name: "Example Advertiser",
          image_url: "javascript:alert(1)",
          link_url: "https://example.com/",
          placement: "top-leaderboard",
          start_date: "2026-12-18",
          end_date: "2027-01-18"
        })
      });
      assert.equal(response.status, 400);
    });
  } finally {
    if (previous !== undefined) process.env.ADMIN_KEY = previous;
    else delete process.env.ADMIN_KEY;
  }
});

test("impression endpoint records only positive numeric IDs", async () => {
  await withServer(async base => {
    const invalid = await fetch(`${base}/api/ads/impression/0`, {
      method: "POST"
    });
    assert.equal(invalid.status, 400);

    const valid = await fetch(`${base}/api/ads/impression/7`, {
      method: "POST"
    });
    assert.equal(valid.status, 200);
    assert.equal((await valid.json()).recorded, true);
  });
});
