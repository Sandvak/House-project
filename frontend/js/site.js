// Общее поведение страниц: меню и загрузка контента.
'use strict';

const menuButton = document.querySelector('.menu-toggle');
const menu = document.querySelector('#site-menu');

function toggleMenu(open) {
  menu.classList.toggle('open', open);
  menuButton.setAttribute('aria-expanded', String(open));
}
menuButton?.addEventListener('click', () => toggleMenu(!menu.classList.contains('open')));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu?.classList.contains('open')) {
    toggleMenu(false);
    menuButton.focus();
  }
});

// --- ЛОГИКА ОБНОВЛЕНИЯ ТЕКСТА И ДОМОВ ---
const isServer = location.protocol === 'http:' || location.protocol === 'https:';

async function updatePageText() {
  const paragraphs = document.querySelectorAll('[data-content]');
  if (!isServer || !paragraphs.length) return;
  try {
    const response = await fetch('http://127.0.0.1:8000/api/leads/');
    if (!response.ok) return;
    const changes = await response.json();
    for (const paragraph of paragraphs) {
      const text = changes[paragraph.dataset.content];
      if (typeof text === 'string' && text.trim()) paragraph.textContent = text;
    }
  } catch { /* По умолчанию показан текст из HTML. */ }
}
updatePageText();

// На главной оставляем три самых популярных доступных объекта.
async function updateFeatured() {
  const container = document.querySelector('#featured-houses');
  if (!container || !isServer || !window.MegaHouses) return;
  const houses = await MegaHouses.load();
  const template = container.firstElementChild;
  const featured = houses.slice().sort((a, b) => b.popularity - a.popularity).slice(0, 3);
  const cards = featured.map(house => {
    const card = template.cloneNode(true);
    const title = 'Дом «' + house.title + '»';
    for (const anchor of card.querySelectorAll('a')) anchor.href = MegaHouses.url(house.id, 'page/');
    card.querySelector('.photo-link').setAttribute('aria-label', 'Открыть ' + title);
    const image = card.querySelector('img');
    image.src = MegaHouses.imagePath(house.image, '') || 'images/hero.webp';
    image.alt = title;
    card.querySelector('.location').textContent = house.district;
    card.querySelector('h3 a').textContent = title;
    card.querySelector('.feature-info p').textContent = house.area + ' м² · ' + house.rooms + ' комн.';
    card.querySelector('strong').textContent = MegaHouses.money.format(house.price);
    return card;
  });
  container.replaceChildren(...cards);
  if (!cards.length) container.textContent = 'Новые дома скоро появятся в каталоге.';
}
updateFeatured();