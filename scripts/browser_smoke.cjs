async page => {
  const base = new URL(page.url()).origin
  const password = 'playnext-browser-fixture-42'
  const stamp = Date.now()
  const register = async label => {
    await page.goto(base + '/#register')
    await page.locator('input[type=email]').fill(`${label}-${stamp}@example.com`)
    await page.locator('input[autocomplete=new-password]').first().fill(password)
    await page.locator('#confirm-password').fill(password)
    await page.locator('form.auth-form button.primary').click()
    await page.waitForURL('**/#preferences')
  }
  const first = () => page.locator('.game-grid .game-card').first()
  await page.setViewportSize({width: 390, height: 844})
  await page.goto(base + '/')
  await page.waitForFunction(() => {
    const artwork = document.querySelector('.featured-art img')
    return artwork?.complete && artwork.naturalWidth > 0 ||
      !!document.querySelector('.featured-art .artwork-fallback')?.textContent.trim()
  })
  await register('browser-a')
  const choice = first().locator('.card-actions button').first()
  await choice.click()
  await page.locator('.selection-dock button.primary').click()
  await page.waitForURL('**/#recommendations')
  const before = await (await page.request.get(base + '/api/me/preferences')).json()
  if (before.game_ids?.length !== 1) throw new Error('Onboarding preference was not persisted')
  await first().locator('.reason p').waitFor()
  const recommendation = await (await page.request.get(base + '/api/discovery')).json()
  if (!recommendation.items?.length || recommendation.items.some(item => before.game_ids.includes(item.game.id))) {
    throw new Error('Recommendations missing or contain a support game')
  }

  await page.goto(base + '/#discover')
  const save = first().locator('.card-actions button[aria-pressed]').first()
  const response = page.waitForResponse(r => r.url().endsWith('/api/me/wishlist') && r.request().method() === 'POST')
  await save.click()
  if (!(await response).ok()) throw new Error('Wishlist write failed')
  await page.goto(base + '/#wishlist')
  await first().waitFor()
  await page.reload()
  await first().waitFor()
  if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) throw new Error('Mobile layout overflows')

  // Hold a real account-A response until the application has switched accounts.
  let captured, release, delivered
  const oldResponse = new Promise(resolve => { captured = resolve })
  const gate = new Promise(resolve => { release = resolve })
  const delivery = new Promise(resolve => { delivered = resolve })
  await page.route('**/api/me/wishlist?page=*', async route => {
    const response = await route.fetch()
    captured(response.status())
    await gate
    await route.fulfill({response}).catch(() => {}) // The app may abort the old request on navigation.
    delivered()
  }, {times: 1})
  try {
    await page.goto(base + '/#discover')
    await page.goto(base + '/#wishlist')
    const status = await Promise.race([oldResponse, new Promise(resolve => setTimeout(() => resolve(0), 5000))])
    if (status !== 200) throw new Error('Unable to capture the first account wishlist response')
    await page.locator('.mobile-logout').click()
    await page.waitForURL('**/#discover')
    await register('browser-b')
    const other = await (await page.request.get(base + '/api/me/preferences')).json()
    const wishlist = await (await page.request.get(base + '/api/me/wishlist')).json()
    if (other.game_ids?.length !== 0 || wishlist.items?.length !== 0) throw new Error('Account state crossed sessions')
    await page.goto(base + '/#wishlist')
    await page.getByRole('heading', {name: 'Một danh sách cho những cuộc chơi sắp tới'}).waitFor()
  } finally {
    release()
  }
  await delivery
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))))
  await page.getByRole('heading', {name: 'Một danh sách cho những cuộc chơi sắp tới'}).waitFor()
  if (await first().count()) throw new Error('Old wishlist response appeared in the second account')
  return {status: 'passed', width: 390, checks: ['local featured artwork', 'register', 'onboarding', 'recommendations', 'save', 'reload', 'logout', 'second account isolation', 'stale wishlist']}
}
