import { test, expect } from '@playwright/test';

test.describe('Paparazzi - Visual Regression', () => {
    test('Dashboard - Light Mode', async ({ page }) => {
        await page.goto('/');
        // Aguarda carregar os cards e gráficos
        await page.waitForSelector('.stats-card', { state: 'visible' });

        // Tira o snapshot do dashboard completo
        await expect(page).toHaveScreenshot('dashboard-light.png', {
            fullPage: true,
            mask: [page.locator('.live-updates-mask')], // Ignora partes que mudam sempre
        });
    });

    test('Model Registry', async ({ page }) => {
        await page.goto('/models');
        await page.waitForSelector('text=Model Registry');
        await expect(page).toHaveScreenshot('model-registry.png', { fullPage: true });
    });

    test('Agent Builder', async ({ page }) => {
        await page.goto('/agents');
        await page.waitForSelector('text=Agent Workspace');
        await expect(page).toHaveScreenshot('agent-registry.png', { fullPage: true });
    });
});
