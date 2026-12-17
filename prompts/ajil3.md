# Ажил 3 — Self-healing локаторын санал: prompt ба AI-ийн хариу

- **AI:** OpenAI Codex (VS Code өргөтгөл, codex-cli 0.177.0-alpha.2.1)
- **Загвар:** `gpt-6-luna` (reasoning effort: xhigh)
- **Огноо:** 2026-12-13, 23:54 (UTC+8)
- **Оролт:** DOM-ыг чатад хуулж өгөөгүй. Codex агент `demo-v1.html`, `demo-v2.html`, `tests_pw/login.spec.ts`-ийг `cat`-аар өөрөө уншсан. Уншсан `demo-v2.html`:

```html
<form class="auth-form">
  <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
  <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
  <button class="btn btn-primary" type="submit">Нэвтрэх</button>
</form>
```

## Prompt

Ажил 3-ын даалгаврын текстийг Codex-д өгсөн. Self-healing хүсэлтийн хэсэг нь:

> • Self-healing туршилт: demo-v2.html-ийн DOM-ыг AI-д өгч "эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго, итгэлцлийн үндэслэлээ тайлбарла" гэж хүс. Санал болгосон локатороор ТУСДАА тест нэмж ажиллуул → results/pw-v2-healed.txt.

Даалгаврын бусад хэсэг (v1 ногоон, v2 TimeoutError, `getByRole('button', { name: 'Нэвтрэх' })` семантик тест, README-ийн 4-6 өгүүлбэрийн харьцуулалт) нэг prompt-д хамт байсан.

## AI-ийн хариу (гол хэсгүүд)

### 1. Эвдрэлийн дүгнэлт ба локаторын санал

> v1 суурь тест **1 passed**, v2 дээр `#loginBtn` хүлээлтээсээ болоод яг 10 секундэд `TimeoutError` өглөө. v2-ийн DOM-д `button.btn-primary` гэсэн ганц submit товч байна; үүнийг AI-ийн self-healing санал болгосон CSS локатор болгон тусдаа тестэд нэмнэ. Семантик `getByRole` тестийг мөн тусад нь гаргана.

### 2. Итгэлцлийн үнэлгээ ба үндэслэл (AI README-д бичсэн)

> Self-healing туршилтын санал болгосон локатор нь `page.locator('button.btn-primary')`; итгэлцлийг **0.90** гэж үнэлэв, учир нь v2 DOM-д ийм ангитай ганц submit товч байна. Локатор v2 дээр ажилласан ч CSS class нь дизайны өөрчлөлтөөр солигдох эрсдэлтэй.

### 3. Санал болгосон локатороор бичсэн тусдаа тест — `tests_pw/self_healing.spec.ts`

```ts
test('self-healing локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('button.btn-primary').click();
});
```

### 4. Эцсийн хариу

> - v1 дээр хуучин `#loginBtn` тест: **1 passed**.
> - v2 дээр хуучин локатор: **10 секундийн `TimeoutError`**.
> - Self-healing `button.btn-primary` локатор v2 дээр: **1 passed**.
> - `getByRole('button', { name: 'Нэвтрэх' })` семантик локатор v1, v2 дээр тус бүр **1 passed**.
>
> Семантик локаторыг урьдчилан сонгох нь эвдрэлээс сэргийлнэ; self-healing нь эвдэрсэн тестийг сэргээхэд тусална гэсэн дүгнэлт хийсэн.
