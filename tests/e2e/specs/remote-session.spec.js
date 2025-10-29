const { test, expect } = require("@playwright/test")

test.describe("Remote Session", () => {
  test.beforeEach(async ({ page }) => {
    // Login first
    await page.goto("/login")
    await page.fill('input[name="username"]', "testuser")
    await page.fill('input[name="password"]', "testpass123")
    await page.click('button[type="submit"]')
    await expect(page).toHaveURL("/dashboard")
  })

  test("should display agent list", async ({ page }) => {
    await expect(page.locator(".agent-list")).toBeVisible()
    await expect(page.locator(".agent-card")).toHaveCount.greaterThan(0)
  })

  test("should connect to agent", async ({ page }) => {
    await page.click(".agent-card:first-child .connect-button")
    await expect(page).toHaveURL(/\/session\/.+/)
    await expect(page.locator(".video-player")).toBeVisible()
  })

  test("should display control panel", async ({ page }) => {
    await page.click(".agent-card:first-child .connect-button")
    await expect(page.locator(".control-panel")).toBeVisible()
    await expect(page.locator('button[title="Screenshot"]')).toBeVisible()
    await expect(page.locator('button[title="File Transfer"]')).toBeVisible()
    await expect(page.locator('button[title="Chat"]')).toBeVisible()
  })

  test("should send mouse events", async ({ page }) => {
    await page.click(".agent-card:first-child .connect-button")
    const videoPlayer = page.locator(".video-player")
    await videoPlayer.click({ position: { x: 100, y: 100 } })
    // Verify mouse event was sent (check network or console logs)
  })

  test("should send keyboard events", async ({ page }) => {
    await page.click(".agent-card:first-child .connect-button")
    const videoPlayer = page.locator(".video-player")
    await videoPlayer.focus()
    await page.keyboard.type("Hello World")
    // Verify keyboard events were sent
  })

  test("should take screenshot", async ({ page }) => {
    await page.click(".agent-card:first-child .connect-button")
    await page.click('button[title="Screenshot"]')
    await expect(page.locator(".screenshot-preview")).toBeVisible()
  })

  test("should open file transfer dialog", async ({ page }) => {
    await page.click(".agent-card:first-child .connect-button")
    await page.click('button[title="File Transfer"]')
    await expect(page.locator(".file-transfer-dialog")).toBeVisible()
  })

  test("should end session", async ({ page }) => {
    await page.click(".agent-card:first-child .connect-button")
    await page.click('button[title="End Session"]')
    await expect(page).toHaveURL("/dashboard")
  })
})
