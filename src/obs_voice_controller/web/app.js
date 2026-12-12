const display = document.querySelector('#display');
const connection = document.querySelector('#connection');
function render(state) {
  display.classList.toggle('hidden', !state.visible);
  display.replaceChildren();
  const label = document.createElement('div'); label.textContent = `${state.label}: ${state.level} / 5`;
  const stars = document.createElement('div'); stars.className = 'stars';
  for (let i = 0; i < 5; i++) { const s = document.createElement('span'); s.textContent = '★'; if (i >= state.level) s.className = 'dim'; stars.appendChild(s); }
  display.append(label, stars);
  if (state.done) { const alert = document.createElement('div'); alert.className = 'done'; alert.textContent = 'Mission complete!'; display.appendChild(alert); }
}
function connect() {
  const ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`);
  ws.onopen = () => { if (connection) connection.textContent = 'Connected'; };
  ws.onmessage = event => render(JSON.parse(event.data).state);
  ws.onclose = () => { if (connection) connection.textContent = 'Disconnected; reconnecting…'; setTimeout(connect, 1000); };
}
connect();
const form = document.querySelector('#command');
if (form) {
  fetch('/api/state').then(r => r.json()).then(data => { document.querySelector('#voice').textContent = data.voice; });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const response = await fetch('/api/command', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({text:document.querySelector('#text').value})});
    const result = await response.json(); document.querySelector('#result').textContent = `Result: ${result.status}`;
  });
}
