const { test, expect } = require("@playwright/test")

test.describe("Login Flow", () => {
  test("should display login form", async ({ page }) => {
    await page.goto("/login")
    await expect(page.locator("h1")).toContainText("Login")
    await expect(page.locator('input[name="username"]')).toBeVisible()
    await expect(page.locator('input[name="password"]')).toBeVisible()
    await expect(page.locator('button[type="submit"]')).toBeVisible()
  })

  test("should login successfully with valid credentials", async ({ page }) => {
    await page.goto("/login")
    await page.fill('input[name="username"]', "testuser")
    await page.fill('input[name="password"]', "testpass123")
    await page.click('button[type="submit"]')

    await expect(page).toHaveURL("/dashboard")
    await expect(page.locator("h1")).toContainText("Dashboard")
  })

  test("should show error with invalid credentials", async ({ page }) => {
    await page.goto("/login")
    await page.fill('input[name="username"]', "wronguser")
    await page.fill('input[name="password"]', "wrongpass")
    await page.click('button[type="submit"]')

    await expect(page.locator(".error-message")).toBeVisible()
    await expect(page.locator(".error-message")).toContainText("Invalid credentials")
  })

  test("should handle MFA verification", async ({ page }) => {
    await page.goto("/login")
    await page.fill('input[name="username"]', "mfauser")
    await page.fill('input[name="password"]', "testpass123")
    await page.click('button[type="submit"]')

    await expect(page.locator('input[name="mfa_code"]')).toBeVisible()
    await page.fill('input[name="mfa_code"]', "123456")
    await page.click('button[type="submit"]')

    await expect(page).toHaveURL("/dashboard")
  })
})
