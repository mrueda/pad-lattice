import {test, expect} from '@playwright/test';
import {desktopBridge} from './desktopTestHarness';
import {compileVisualFrame} from '../src/surfaceModel';
import type {SurfaceView} from '../src/types';

const view: SurfaceView = {selected_state: 'running', frame: 0, available_actions: ['stop'],
  overflow_count: 0, activity_motion: false, control_revision: 1,
  sessions: [{slot: 0, label: 'Test session', state: 'running', selected: true, accent: 'cyan'}]};

for (const platform of ['linux', 'macos']) {
  test(`${platform} window controls preserve the service`, async ({page}) => {
    const calls: string[] = [];
    let fail = false;
    await desktopBridge(page, method => {
      calls.push(method);
      if (method === 'desktop_platform') return platform;
      if (method === 'minimize_window') {
        if (fail) throw Error('Window manager unavailable');
        return null;
      }
      if (method === 'status') return {version: '0.2.1', settings: {}, inputs: [], outputs: [], profiles: [], midi: null};
      if (method === 'paired_devices') return {devices: []};
      if (method === 'attention') return {sessions: [], revision: 1, overflow_count: 0};
      if (method === 'list_conversations') return {available: true, conversations: []};
      if (method === 'inspect_codex') return {available: true};
      if (method === 'snapshot') return {messages: [{protocol: 1, type: 'authenticated', admin: true},
        {protocol: 1, type: 'surface', visual_protocol: 1, view, visual_frame: compileVisualFrame(view)}]};
      return {};
    });
    await page.goto('/');
    await expect.poll(() => calls.includes('desktop_platform')).toBe(true);
    const button = page.getByRole('button', {name: 'Minimize window'});
    if (platform === 'macos') {
      await expect(button).toHaveCount(0);
      return;
    }
    await expect(button).toBeVisible();
    await page.screenshot({path: test.info().outputPath('linux-window-controls.png'), fullPage: true});
    await button.click();
    await expect.poll(() => calls.filter(method => method === 'minimize_window').length).toBe(1);
    expect(calls).not.toContain('disconnect_device');
    expect(calls).not.toContain('detach_conversation');
    await page.getByRole('button', {name: 'Maximize pad', exact: true}).click();
    await expect(button).toBeVisible();
    await button.click();
    await expect.poll(() => calls.filter(method => method === 'minimize_window').length).toBe(2);
    fail = true;
    await button.click();
    await expect(page.getByRole('alert')).toHaveText('Could not minimize the window.');
  });
}
