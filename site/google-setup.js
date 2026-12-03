/* BuildCalc: Google CMP bootstrap; GTM remains blocked without affirmative analytics consent. */
(function () {
  'use strict';
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  window.gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied',
    ad_personalization: 'denied', analytics_storage: 'denied'
  });
  window.gtag('set', 'ads_data_redaction', true);
  window.googlefc = window.googlefc || {};
  window.googlefc.callbackQueue = window.googlefc.callbackQueue || [];
  function loadGtm() {
    if (document.getElementById('google-tag-manager')) return;
    var status = window.googlefc.getGoogleConsentModeValues && window.googlefc.getGoogleConsentModeValues();
    if (!status || status.analyticsStoragePurposeConsentStatus !== 1) return;
    window.dataLayer.push({'gtm.start': Date.now(), event: 'gtm.js'});
    var tag = document.createElement('script');
    tag.id = 'google-tag-manager'; tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-K2ZHS7DB';
    document.head.appendChild(tag);
  }
  window.googlefc.callbackQueue.push({CONSENT_MODE_DATA_READY: loadGtm});
  // CMP handles changes to Google consent signals. GTM tags must additionally
  // require consent and use a per-host trigger; no analytics tags are installed here.
  var tag = document.createElement('script');
  tag.async = true; tag.crossOrigin = 'anonymous'; tag.id = 'google-adsense-script';
  tag.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2189538164956745';
  document.head.appendChild(tag);
})();
