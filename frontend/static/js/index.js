(function () {
  const tabData = {
    descriptions: {
      eyebrow: '01 · Copywriting Engine',
      title: 'Compelling Product Descriptions',
      desc: 'Turn dry technical specs into benefit-driven stories tailored to your buyers\' exact needs and price point.',
      preview: '"Block out the noise and lock into what matters with the AuraSound Pro Wireless Bluetooth Headphones. Pair 38dB of Active Noise Cancellation with 40 hours of uninterrupted playback—engineered for everyday life at ₦35,000."'
    },
    headlines: {
      eyebrow: '02 · Campaign Hooks',
      title: 'Attention-Grabbing Headlines',
      desc: 'Generate three distinct advertising angles ready for landing pages, display banners, and paid social campaigns.',
      preview: '1. Silence the Commute. 40 Hours of Studio Sound for ₦35,000.\n2. Focus Anywhere with 38dB Active Noise Cancellation.\n3. Two Devices. Zero Wires. All-Day Comfort Built for Work & Play.'
    },
    social: {
      eyebrow: '03 · Social Distribution',
      title: 'Social Media Advertisements',
      desc: 'Scroll-stopping captions formatted with opening hooks, scannable value bullets, and ready-to-post hashtags.',
      preview: 'Tired of noisy calls and tangled cables? Meet AuraSound Pro.\n• 38dB Active Noise Cancellation\n• 40-hour battery + USB-C fast charge\nUpgrade your sound for ₦35,000 today. #WirelessHeadphones #AuraSoundPro'
    },
    cta: {
      eyebrow: '04 · Conversion Closing',
      title: 'Persuasive Calls to Action',
      desc: 'Clear, confident closing lines engineered to turn casual readers into paying customers without sounding pushy.',
      preview: '"Order Your AuraSound Pro Today — ₦35,000 with Nationwide Delivery & 1-Year Warranty."'
    },
    keywords: {
      eyebrow: '05 · Search & Ad Targeting',
      title: 'Relevant Marketing Keywords',
      desc: 'High-intent search and ad keywords so the right buyers discover your product faster across search and social.',
      preview: 'wireless bluetooth headphones · noise cancelling headphones · headphones under 40000 naira · 40hr battery headphones · bluetooth 5.3 headset'
    }
  };

  const tabs = document.querySelectorAll('.feature-tab');
  tabs.forEach((tab) => {
    tab.addEventListener('click', function () {
      const key = tab.getAttribute('data-tab');
      const item = tabData[key];
      if (!item) return;

      tabs.forEach((currentTab) => {
        const active = currentTab === tab;
        currentTab.setAttribute('aria-selected', active ? 'true' : 'false');
        currentTab.className = active
          ? 'feature-tab px-4 py-2.5 rounded-full bg-electric-violet text-crisp-white font-label text-label-md transition-colors duration-state-change'
          : 'feature-tab px-4 py-2.5 rounded-full bg-obsidian-card border border-obsidian-border text-silver-slate hover:text-crisp-white font-label text-label-md transition-colors duration-state-change';
      });

      document.getElementById('tab-eyebrow').textContent = item.eyebrow;
      document.getElementById('tab-title').textContent = item.title;
      document.getElementById('tab-desc').textContent = item.desc;
      const previewEl = document.getElementById('tab-preview');
      previewEl.textContent = item.preview;
      previewEl.classList.add('whitespace-pre-line');
    });
  });

  const quickForm = document.getElementById('hero-quick-form');
  if (quickForm) {
    quickForm.addEventListener('submit', function (event) {
      event.preventDefault();
      const value = document.getElementById('hero-product-input').value.trim();
      if (value) {
        try {
          localStorage.setItem('marketmind_quick_product', value);
        } catch (error) {
          // Navigation still works when storage is unavailable.
        }
      }
      window.location.href = '/campaign-generator';
    });
  }
})();
