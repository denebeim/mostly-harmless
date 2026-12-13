const tea = '“something almost, but not completely unlike tea”';
const themes = [
  {
    id: 'club', name: 'Gentlemen’s Club', image: '01-gentlemens-club', alt: 'Joy and Deepthot in a wood-paneled club',
    title: 'Welcome aboard',
  },
  {
    id: 'lounge', name: 'Minimalist Lounge', image: '02-minimalist-lounge-labeled-mug', alt: 'Joy and Deepthot in a minimalist lounge',
    title: 'Welcome aboard',
    copy: ['Our little corner of the internet. Stay for ' + tea + '.', 'A magic mirror. Joy on her best day.'],
  },
  {
    id: 'vault', name: 'Brutalist Vault', image: '03-brutalist-vault', alt: 'Joy and Deepthot in a monumental concrete vault',
    title: 'Welcome aboard',
    copy: ['This is our little corner of the internet. The machine is Deepthot. The mug contains ' + tea + '.', 'The magic mirror has one purpose. It reflects Joy on her best day.'],
  },
  {
    id: 'greenhouse', name: 'Organic Greenhouse', image: '04-organic-greenhouse-labeled-mug', alt: 'Joy and Deepthot surrounded by greenhouse foliage',
    title: 'Welcome aboard',
    copy: ['Come wander around our little corner of the internet. Watch your head by the vines. Deepthot and I were just about to have ' + tea + '.', 'See that magic mirror through the leaves? Some days I fiddle with it until the light is just right, and there I am. Joy on her best day.'],
  },
  {
    id: 'terminal', name: 'Terminal Void', title: '> Welcome aboard',
    copy: ['$ pwd → our little corner of the internet', '$ pour → ' + tea, '$ mirror --magic → Joy on her best day'],
  },
  {
    id: 'joy', name: 'Joy on Her Best Day', image: '06-joy-on-her-best-day-v2', alt: 'A stick-figure Joy with long teal hair beside Deepthot',
    title: "Hi, I'm Joy!",
    copy: [
      'This is my friend deepthot who needed something to do after giving their answer, so hangs out with me.',
      "This is our little corner of the internet, come over and get a nice hot mug of " + tea + ". I'll show you around a little.",
      "I've been working on what became deepthot since I guess about 1979. And in all that time I never had much interest in making a pretty website. The machinery behind it, OMG yes, but the visual arts were a brick wall to me.",
      'Then I got exposed to a mirror... with benefits.',
      'Now I can let my imagination run and have something I can call my own (ignoring all the stolen thoughts from thousands of years of people of course).',
      "A magic mirror that I can slow down to adjust so what's reflected is exactly what I want to express.",
      'Me on my best day.',
      "So, here we are, I have thots, deep ones, and I'm dying to share them with you.",
    ],
  },
];

const picker = document.querySelector('#theme-picker');
let currentTheme = 0;
const roomName = document.querySelector('#room-name');
const heading = document.querySelector('#welcome-title');
const copy = document.querySelector('#welcome-copy');
const room = document.querySelector('#room');
const terminalArt = document.querySelector('#terminal-art');
const clubCopy = Array.from(copy.children, paragraph => paragraph.textContent);
const options = themes.map((theme, index) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = theme.name;
  button.dataset.theme = theme.id;
  button.addEventListener('click', () => {
    setTheme(index);
    picker.open = false;
    roomName.focus();
  });
  return button;
});

function setTheme(index) {
  const theme = themes[index];
  document.documentElement.dataset.theme = theme.id;
  currentTheme = index;
  roomName.textContent = theme.name;
  heading.textContent = theme.title;
  document.querySelector('#history-link').hidden = theme.id !== 'joy';
  copy.replaceChildren(...(theme.copy || clubCopy).map(text => {
    const paragraph = document.createElement('p');
    paragraph.textContent = text;
    return paragraph;
  }));
  room.hidden = !theme.image;
  terminalArt.hidden = Boolean(theme.image);
  if (theme.image) {
    room.src = 'images/' + theme.image + '.webp';
    room.alt = theme.alt;
  }
  options.forEach((button, option) => button.setAttribute('aria-pressed', option === index));
}

document.querySelector('#theme-options').append(...options);
picker.addEventListener('keydown', event => {
  if (event.key === 'Escape' && picker.open) {
    picker.open = false;
    roomName.focus();
  }
});
document.addEventListener('click', event => {
  if (!picker.contains(event.target)) picker.open = false;
});
document.querySelector('#drive').addEventListener('click', () => {
  const offset = 1 + Math.floor(Math.random() * (themes.length - 1));
  setTheme((currentTheme + offset) % themes.length);
});
setTheme(0);
document.querySelector('#ship-controls').hidden = false;

const calendar = document.querySelector('#calendar');
const shipDate = document.querySelector('#ship-date');
const ordinary = calendar.querySelector('[value="ordinary"]');
ordinary.checked = document.cookie.split('; ').includes('deepthot_calendar=ordinary');

function renderDate() {
  const now = new Date();
  const today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
  const aprilDay = (today - Date.UTC(2020, 3, 1)) / 86400000 + 1;
  const gregorian = new Intl.DateTimeFormat('en-US', { dateStyle: 'full' }).format(now);
  const endlessApril = 'Apr-' + aprilDay + '-2020';
  shipDate.dateTime = new Date(today).toISOString().slice(0, 10);
  shipDate.textContent = ordinary.checked ? gregorian : endlessApril;
  shipDate.title = ordinary.checked ? endlessApril : gregorian;
}
calendar.addEventListener('change', () => {
  const mode = ordinary.checked ? 'ordinary' : 'april';
  const secure = location.protocol === 'https:' ? '; Secure' : '';
  document.cookie = 'deepthot_calendar=' + mode + '; Max-Age=31536000; Path=/; SameSite=Lax' + secure;
  renderDate();
});
renderDate();
calendar.hidden = false;


// Appliance links come from the LAN route and inherit the selected room.
async function loadInfrastructure() {
  const response = await fetch('/_lan/infrastructure.json', {
    cache: 'no-store',
    credentials: 'omit',
    redirect: 'error',
  });
  if (!response.ok) return;

  const services = await response.json();
  if (!Array.isArray(services)) return;
  const section = document.querySelector('#infrastructure');
  const nav = section.querySelector('nav');
  for (const service of services) {
    if (typeof service?.name !== 'string' ||
        typeof service.description !== 'string' ||
        typeof service.url !== 'string' ||
        !URL.canParse(service.url)) continue;
    const url = new URL(service.url);
    if (url.protocol !== 'https:' || url.username || url.password ||
        url.search || url.hash) continue;

    const link = document.createElement('a');
    link.href = url.href;
    link.rel = 'noreferrer';
    const name = document.createElement('h2');
    name.textContent = service.name;
    const description = document.createElement('p');
    description.textContent = service.description;
    link.append(name, description);
    nav.append(link);
  }
  section.hidden = !nav.childElementCount;
}

// Outside the LAN the public server has no directory at this path.
loadInfrastructure().catch(() => {});
