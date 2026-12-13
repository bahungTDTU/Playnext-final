async page => {
  const base = new URL(page.url()).origin
  await page.goto(base+'/?qa=research#research')
  const context = page.locator('#recommendation-context')
  await context.selectOption('f3')
  const chooser = page.locator('#recommendation-model')
  await page.locator('.model-demo summary').click()
  await chooser.selectOption('bpr')
  const expected = await (await page.request.get(base+'/api/admin/recommendations?context=f3&model=bpr')).json()
  await page.waitForFunction(title=>document.querySelector('.game-grid .title-link')?.textContent===title,expected.items[0].game.title)
  const displayed = await page.locator('.game-grid .title-link').allTextContents()
  if (JSON.stringify(displayed)!==JSON.stringify(expected.items.map(x=>x.game.title))) throw new Error('Research preview differs from API')
  if (!(await page.locator('main').innerText()).includes(expected.model_version)) throw new Error('Missing research version')
  return {status:'passed',context:expected.context,model:expected.method,version:expected.model_version,items:displayed.length}
}
