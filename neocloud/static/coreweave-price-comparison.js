/* Reader-entered price observations are local, independent of the dated call. */
(() => {
  'use strict';
  const finite = value => typeof value === 'number' && Number.isFinite(value);
  const clone = value => JSON.parse(JSON.stringify(value));
  const today = () => new Date().toISOString().slice(0, 10);
  const usd = value => '$' + value.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const pct = value => (value >= 0 ? '+' : '') + value.toFixed(2) + '%';

  function initialize(root) {
    if (root.dataset.comparisonReady === 'true') return;
    const json = root.querySelector('#cdb-comparison-json');
    let seed;
    try { seed = JSON.parse(json.textContent); } catch { return; }
    const original = clone(seed.original);
    const blank = {...seed.comparison, basis: 'reader_entered', date: null, price_usd: null, return_pct: null, meets_price_hurdle: null};
    const date = root.querySelector('#cdb-comparison-date');
    const price = root.querySelector('#cdb-comparison-price');
    const result = root.querySelector('#cdb-comparison-result');
    const error = root.querySelector('#cdb-comparison-error');
    const form = root.querySelector('[data-price-comparison-form]');
    let previouslyCompared = false;

    function output(comparison = blank) {
      const snapshot = {...clone(seed), original: clone(original), comparison: {...comparison}};
      json.textContent = JSON.stringify(snapshot, null, 2);
      return snapshot;
    }

    function fail(message, field, announce) {
      output();
      result.textContent = message;
      error.textContent = announce ? message : '';
      error.hidden = !announce;
      if (field) field.setAttribute('aria-invalid', 'true');
    }

    function update(announce = false) {
      date.removeAttribute('aria-invalid');
      price.removeAttribute('aria-invalid');
      error.hidden = true;
      error.textContent = '';
      date.max = today();
      const dateText = date.value;
      const priceText = price.value.trim();
      if (!dateText || !priceText) {
        fail('Enter both a later observation date and a price to compare.', !dateText ? date : price, announce || previouslyCompared);
        return;
      }
      const parsedDate = new Date(dateText + 'T00:00:00Z');
      if (!/^\d{4}-\d{2}-\d{2}$/.test(dateText) || !Number.isFinite(parsedDate.getTime())
          || parsedDate.toISOString().slice(0, 10) !== dateText) {
        fail('Enter a valid observation date.', date, true);
        return;
      }
      if (dateText <= original.date) {
        fail('The observation date must be later than ' + original.date + '.', date, true);
        return;
      }
      if (dateText > today()) {
        fail('The observation date cannot be later than today in UTC.', date, true);
        return;
      }
      const decimal = /^\+?(?:\d+(?:\.\d*)?|\.\d+)$/.test(priceText);
      const fraction = (priceText.split('.')[1] || '').replace(/0+$/, '');
      const entered = Number(priceText);
      if (!decimal || !Number.isFinite(entered) || entered <= 0) {
        fail('Enter a positive, finite USD price without a currency symbol.', price, true);
        return;
      }
      if (fraction.length > 2) {
        fail('Use at most two decimal places in USD per share.', price, true);
        return;
      }
      const value = seed.base_value_usd;
      const hasValue = finite(value) && value >= 0;
      const threshold = seed.threshold_usd;
      const comparison = {
        ...blank, date: dateText, price_usd: entered,
        return_pct: hasValue ? 100 * (value / entered - 1) : null,
        meets_price_hurdle: hasValue && finite(threshold) ? entered <= threshold : null,
      };
      output(comparison);
      previouslyCompared = true;
      if (!hasValue) {
        result.textContent = dateText + ' · reader-entered ' + usd(entered) + '. A current model value is not established; upside and the price hurdle remain unavailable. The original dated call is unchanged.';
        return;
      }
      const hurdle = comparison.meets_price_hurdle === null ? 'Price hurdle is not established.'
        : comparison.meets_price_hurdle ? 'Price hurdle met (inclusive).' : 'Price hurdle not met.';
      const observation = document.createElement('p');
      observation.textContent = dateText + ' · reader-entered ' + usd(entered);
      const label = document.createElement('p');
      label.textContent = 'Modeled upside';
      const upside = document.createElement('strong');
      upside.dataset.comparisonUpside = '';
      upside.textContent = pct(comparison.return_pct);
      const criterion = document.createElement('p');
      criterion.textContent = hurdle + ' Financing conditions still apply.';
      result.replaceChildren(observation, label, upside, criterion);
    }

    form.addEventListener('submit', event => { event.preventDefault(); update(true); });
    for (const field of [date, price]) {
      field.addEventListener('input', () => update(false));
      field.addEventListener('change', () => update(false));
    }
    date.addEventListener('focus', () => { date.max = today(); });
    root.querySelector('[data-comparison-reset]').addEventListener('click', () => {
      form.reset();
      previouslyCompared = false;
      date.removeAttribute('aria-invalid');
      price.removeAttribute('aria-invalid');
      error.hidden = true;
      error.textContent = '';
      output();
      result.textContent = 'Enter both date and price.';
    });
    date.max = today();
    output();
    root.dataset.comparisonReady = 'true';
  }

  function start() { document.querySelectorAll('[data-price-comparison]').forEach(initialize); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once: true});
  else start();
})();
