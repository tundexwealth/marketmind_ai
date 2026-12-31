(function () {
  const status = document.getElementById('results-status');
  const regenerateButton = document.getElementById('btn-regenerate');
  const regenerateLabel = regenerateButton.querySelector('.font-label');

  function setStatus(message, isError) {
    status.textContent = message;
    status.classList.toggle('hidden', !message);
    status.classList.toggle('text-soft-lavender', !isError);
    status.classList.toggle('text-crisp-white', isError);
  }

  function setRegenerateLoading(isLoading) {
    regenerateButton.disabled = isLoading;
    regenerateButton.setAttribute('aria-busy', isLoading ? 'true' : 'false');
    regenerateLabel.textContent = isLoading
      ? 'Regenerating...'
      : 'Regenerate Campaign';
  }

  function getStoredJson(key) {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : null;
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

  async function requestCampaign(brief) {
    const payload = {
      product_name: brief.name,
      price: Number(brief.price),
      currency: normalizeCurrency(brief.currency),
      features: brief.features.split(/\n+/).map((feature) => feature.trim()).filter(Boolean),
      target_audience: brief.audience,
      objective: brief.objective,
      tone: brief.tone
    };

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

  function formatPrice(currency, price) {
    const num = Number(String(price).replace(/[^0-9.]/g, ''));
    if (!isNaN(num) && num > 0) {
      return `${num.toLocaleString('en-US', {
        maximumFractionDigits: 2
      })} ${currency}`;
    }
    return `${price} ${currency}`;
  }

  function formatMoneyReferences(text, price) {
    const rawPrice = String(price).replace(/[^0-9.]/g, '');
    if (!rawPrice) return text;

    const escapedPrice = rawPrice.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const pricePattern = new RegExp(
      `(?:[₦$£€]\\s*)?(?<![0-9.,])${escapedPrice}(?![0-9.,])`,
      'g'
    );
    const num = Number(rawPrice);
    const formattedNumber = num.toLocaleString('en-US', {
      maximumFractionDigits: 2
    });
    return text.replace(pricePattern, () => formattedNumber);
  }

  function renderCampaign(campaign, brief) {
    const formattedPrice = formatPrice(
      normalizeCurrency(brief.currency),
      brief.price
    );
    document.getElementById('res-product-name').textContent = brief.name;
    document.getElementById('res-product-price').textContent = formattedPrice;
    document.getElementById('res-tone').textContent = `${brief.tone} Tone`;
    document.getElementById('res-objective').textContent = brief.objective;

    document.getElementById('res-description').textContent =
      formatMoneyReferences(
        campaign.product_description,
        brief.price
      );
    document.getElementById('res-headline-1').textContent =
      formatMoneyReferences(
        campaign.headlines[0],
        brief.price
      );
    document.getElementById('res-headline-2').textContent =
      formatMoneyReferences(
        campaign.headlines[1],
        brief.price
      );
    document.getElementById('res-headline-3').textContent =
      formatMoneyReferences(
        campaign.headlines[2],
        brief.price
      );
    document.getElementById('res-social').textContent =
      formatMoneyReferences(
        campaign.social_media_ad,
        brief.price
      );
    document.getElementById('res-cta').textContent =
      formatMoneyReferences(
        campaign.call_to_action,
        brief.price
      );

    const keywordsContainer = document.getElementById('res-keywords');
    keywordsContainer.replaceChildren();
    campaign.keywords.forEach((keyword) => {
      const element = document.createElement('span');
      element.className =
        'px-3.5 py-1.5 rounded-full bg-obsidian-well border border-obsidian-border font-mono text-label-md text-crisp-white';
      element.textContent = formatMoneyReferences(
        keyword,
        brief.price
      );
      keywordsContainer.appendChild(element);
    });
  }

  function clearCampaign() {
    document.getElementById('res-product-name').textContent = 'No campaign loaded';
    document.getElementById('res-product-price').textContent = '';
    document.getElementById('res-tone').textContent = '';
    document.getElementById('res-objective').textContent = '';
    document.getElementById('res-description').textContent = '';
    document.getElementById('res-headline-1').textContent = '';
    document.getElementById('res-headline-2').textContent = '';
    document.getElementById('res-headline-3').textContent = '';
    document.getElementById('res-social').textContent = '';
    document.getElementById('res-cta').textContent = '';
    document.getElementById('res-keywords').replaceChildren();
  }

  let brief;
  let campaign;
  let storageError = false;
  try {
    brief = getStoredJson('marketmind_campaign_brief');
    campaign = getStoredJson('marketmind_campaign_response');
  } catch (error) {
    storageError = true;
    setStatus('Saved campaign data is invalid. Please generate a new campaign.', true);
  }

  if (brief && campaign) {
    renderCampaign(campaign, brief);
  } else if (!storageError) {
    clearCampaign();
    setStatus('No generated campaign was found. Create one from the generator.', true);
  } else {
    clearCampaign();
  }

  regenerateButton.addEventListener('click', async function () {
    if (!brief) {
      setStatus('No product brief was found. Please generate a new campaign.', true);
      return;
    }

    setRegenerateLoading(true);
    setStatus('Contacting MarketMind AI...', false);

    try {
      campaign = await requestCampaign(brief);
      localStorage.setItem('marketmind_campaign_response', JSON.stringify(campaign));
      renderCampaign(campaign, brief);
      setStatus('Campaign regenerated from MarketMind AI.', false);
    } catch (error) {
      setStatus(error.message, true);
    } finally {
      setRegenerateLoading(false);
    }
  });

  document.getElementById('btn-start-new').addEventListener('click', function () {
    try {
      localStorage.removeItem('marketmind_campaign_brief');
      localStorage.removeItem('marketmind_campaign_response');
    } catch (error) {
      setStatus('Saved campaign data could not be cleared.', true);
    }
  });

  document.querySelectorAll('.copy-btn').forEach((btn) => {
    btn.addEventListener('click', function () {
      const targetId = btn.getAttribute('data-copy-target');
      const element = document.getElementById(targetId);
      if (!element) return;
      const text = targetId === 'res-keywords'
        ? Array.from(element.querySelectorAll('span')).map((span) => span.textContent.trim()).join(', ')
        : element.textContent.trim();

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).catch(function () {});
      }

      const icon = btn.querySelector('.copy-icon');
      const label = btn.querySelector('.copy-label');
      const originalLabel = label.textContent;
      icon.textContent = 'check';
      label.textContent = 'Copied';
      btn.classList.add('bg-success-container', 'text-on-success-container', 'border-success');
      setTimeout(function () {
        icon.textContent = 'content_copy';
        label.textContent = originalLabel;
        btn.classList.remove('bg-success-container', 'text-on-success-container', 'border-success');
      }, 1500);
    });
  });
})();
