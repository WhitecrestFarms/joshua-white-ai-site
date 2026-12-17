document.getElementById('print-recipe')?.addEventListener('click', () => window.print());
const search = document.getElementById('recipe-search');
const category = document.getElementById('recipe-category');
if (search && category) {
  document.querySelector('.recipe-filters').hidden = false;
  const cards = [...document.querySelectorAll('.recipe-card')];
  const filter = () => {
    let count = 0;
    for (const card of cards) {
      const matches = card.dataset.search.includes(search.value.trim().toLowerCase()) &&
        (!category.value || JSON.parse(card.dataset.categories).includes(category.value));
      card.hidden = !matches;
      count += Number(matches);
    }
    document.getElementById('recipe-results').textContent = `${count} recipe${count === 1 ? '' : 's'} found`;
    document.getElementById('no-results').hidden = count !== 0;
  };
  search.addEventListener('input', filter);
  category.addEventListener('change', filter);
  filter();
}
