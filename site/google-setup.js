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
    var granted = window.googlefc.ConsentModePurposeStatusEnum?.CONSENT_MODE_PURPOSE_STATUS_GRANTED;
    if (location.hostname !== 'buildcalc-be5.pages.dev' || navigator.globalPrivacyControl === true || typeof granted !== 'number' || !status || status.analyticsStoragePurposeConsentStatus !== granted) return;
    window.gtag('consent', 'update', {analytics_storage:'granted'});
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

/* Author/contact navigation: direct links to a first-party page; no automatic mail client. */
;(()=>{const labels={"es": "Sobre mí y contacto", "en": "About me and contact", "fr": "À propos de moi et contact", "de": "Über mich und Kontakt", "pt": "Sobre mim e contacto", "it": "Chi sono e contatti"};const fix=()=>{const lang=document.documentElement.lang.split('-')[0],label=labels[lang]||labels.en,target=(lang==="en"?"/":"/"+lang+"/")+"contact/";if(location.pathname.replace(/\/$/,"")===target.replace(/\/$/,""))return;
const navs=[...document.querySelectorAll('header a,footer a,nav a,.nova-contact a')];for(const a of navs){const href=a.getAttribute('href')||"",txt=a.textContent.trim(),low=txt.toLowerCase();if((href.startsWith("mailto:franvidalmartinezz@gmail.com")&&!low.includes("@"))||(/\/(legal|aviso-legal)(?:\/|\.html)?$/.test(href)&&/contact|kontakt|contatt|corr[eé]o/i.test(low))||/\/contact\/$/.test(href)){a.setAttribute("href",target);a.textContent=label}}
const footer=document.querySelector("footer");if(footer&&!footer.querySelector('a[href="'+target+'"]')){const a=document.createElement("a");a.href=target;a.textContent=label;(footer.querySelector("nav:not(.locale-links):not(.language-links),.footlinks")||footer).append(a)}};
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",fix);else fix();window.addEventListener("load",fix);})();
