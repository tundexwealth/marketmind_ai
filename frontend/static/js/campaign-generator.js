(function () {
  let selectedTone = 'Persuasive';
  const toneBtns = document.querySelectorAll('.tone-option');
  const form = document.getElementById('generator-form');
  const btnSample = document.getElementById('btn-fill-sample');
  const btnSubmit = document.getElementById('btn-submit-campaign');
  const submitLabel = btnSubmit.querySelector('span');
  const status = document.getElementById('generator-status');

  function setStatus(message, isError) {
    status.textContent = message;
    status.classList.toggle('hidden', !message);
    status.classList.toggle('text-soft-lavender', !isError);
    status.classList.toggle('text-crisp-white', isError);
  }

  function setLoading(isLoading) {
    btnSubmit.disabled = isLoading;
    btnSubmit.setAttribute('aria-busy', isLoading ? 'true' : 'false');
    submitLabel.textContent = isLoading
      ? 'Generating Your Campaign...'
      : 'Generate My Marketing Campaign →';
  }

  function normalizeCurrency(currency) {
    const currencyCodes = {
      '₦': 'NGN',
      '$': 'USD',
      '£': 'GBP',
      '€': 'EUR'
    };
    return currencyCodes[currency] || currency;
  }

  function parseApiError(detail) {
    if (Array.isArray(detail)) {
      return detail.map((item) => item.msg || item).join(' ');
    }
    return detail || 'The campaign could not be generated.';
  }

  async function requestCampaign(payload) {
    const response = await fetch('/api/v1/marketing/generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(payload)
    });

    let data;
    try {
      data = await response.json();
    } catch (error) {
      throw new Error('The server returned an invalid response.');
    }

    if (!response.ok) {
      throw new Error(parseApiError(data.detail));
    }

    return data;
  }

  try {
    const savedBrief = localStorage.getItem('marketmind_campaign_brief');
    if (savedBrief) {
      const brief = JSON.parse(savedBrief);
      document.getElementById('gen-name').value = brief.name || '';
      document.getElementById('gen-currency').value =
        normalizeCurrency(brief.currency || 'NGN');
      document.getElementById('gen-price').value = brief.price || '';
      document.getElementById('gen-features').value = brief.features || '';
      document.getElementById('gen-audience').value = brief.audience || '';
      document.getElementById('gen-objective').value = brief.objective || 'Sales Conversion';
      selectedTone = brief.tone || 'Persuasive';
      selectTone(selectedTone);
    }

    const quickName = localStorage.getItem('marketmind_quick_product');
    if (quickName) {
      document.getElementById('gen-name').value = quickName;
      localStorage.removeItem('marketmind_quick_product');
    }
  } catch (error) {
    setStatus('Saved form data could not be loaded. You can still enter a new campaign.', true);
  }

  function selectTone(tone) {
    selectedTone = tone;
    toneBtns.forEach((btn) => {
      const isMatch = btn.getAttribute('data-tone') === tone;
      btn.setAttribute('aria-checked', isMatch ? 'true' : 'false');
      const sub = btn.querySelectorAll('span')[1];
      if (isMatch) {
        btn.className = 'tone-option text-left rounded-md border-2 border-electric-violet bg-violet-glow p-gutter-md flex flex-col gap-gutter-xs transition-colors duration-state-change';
        if (sub) sub.className = 'font-body text-label-sm text-crisp-white';
      } else {
        btn.className = 'tone-option text-left rounded-md border border-obsidian-border bg-obsidian-well p-gutter-md flex flex-col gap-gutter-xs hover:border-soft-lavender transition-colors duration-state-change';
        if (sub) sub.className = 'font-body text-label-sm text-silver-slate';
      }
    });
  }

  toneBtns.forEach((btn) => {
    btn.addEventListener('click', function () {
      selectTone(btn.getAttribute('data-tone'));
    });
  });

  btnSample.addEventListener('click', function () {
    document.getElementById('gen-name').value = 'AuraSound Pro Wireless Bluetooth Headphones';
    document.getElementById('gen-currency').value = 'NGN';
    document.getElementById('gen-price').value = '35000';
    document.getElementById('gen-features').value = 'Active Noise Cancellation up to 38dB for distraction-free focus\n40-hour battery life with rapid USB-C charging\nBluetooth 5.3 with seamless dual-device pairing\nUltra-soft memory foam ear cushions and foldable travel frame';
    document.getElementById('gen-audience').value = 'Remote professionals, daily commuters, and music lovers';
    document.getElementById('gen-objective').value = 'Sales Conversion';
    selectTone('Persuasive');
  });

  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    const brief = {
      name: document.getElementById('gen-name').value.trim() || 'AuraSound Pro Wireless Bluetooth Headphones',
      currency: normalizeCurrency(document.getElementById('gen-currency').value),
      price: document.getElementById('gen-price').value.trim() || '35000',
      features: document.getElementById('gen-features').value.trim(),
      audience: document.getElementById('gen-audience').value.trim() || 'Remote professionals, daily commuters, and music lovers',
      objective: document.getElementById('gen-objective').value,
      tone: selectedTone
    };

    const apiPayload = {
      product_name: brief.name,
      price: Number(brief.price),
      currency: brief.currency,
      features: brief.features.split(/\n+/).map((feature) => feature.trim()).filter(Boolean),
      target_audience: brief.audience,
      objective: brief.objective,
      tone: brief.tone
    };

    setLoading(true);
    setStatus('Contacting MarketMind AI...', false);

    try {
      const campaign = await requestCampaign(apiPayload);
      localStorage.setItem('marketmind_campaign_brief', JSON.stringify(brief));
      localStorage.setItem('marketmind_campaign_response', JSON.stringify(campaign));
      window.location.href = '/campaign-results';
    } catch (error) {
      setStatus(error.message, true);
      setLoading(false);
    }
  });
})();
