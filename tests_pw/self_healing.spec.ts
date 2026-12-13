import { test } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

test('self-healing локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('button.btn-primary').click();
});
