/* voir.ma measurement: GA4 and/or the Google Ads tag with Consent Mode v2 (advanced).
   The tag loads for everyone with all consent DENIED: no cookies, only cookieless pings, so Google Ads can
   model conversions from visitors who refuse or ignore the banner. "Accepter" switches cookies on.
   Works with either ID alone: Ads-only counts contact clicks as conversions (needs a label in AW_LABELS).
   Sends clicks and interface choices only: never message text, phone numbers or any form content.
   IDs come from build.py (GA_ID, AW_ID, AW_LABELS) through data-* attributes on this script tag.

   Events (all carry page_language = fr | ar):
     whatsapp_click, phone_click, directions_click  -> key events / Google Ads conversions
     social_click, language_switch, faq_open, frame_finder, lens_explainer, photo_zoom -> engagement
   Each click event carries link_location (section of the page) and link_text. */
( () => {
	'use strict';
	const me = document.currentScript;
	const ID = me && me.dataset.ga;
	const AW = me && me.dataset.aw;
	let LABELS = {};
	try { LABELS = JSON.parse( ( me && me.dataset.awLabels ) || '{}' ); } catch ( _ ) {}
	const KEY = 'voirma-consent';
	const LANG = document.documentElement.lang.startsWith( 'ar' ) ? 'ar' : 'fr';
	if ( ! ID && ! AW ) return;

	const TXT = LANG === 'ar' ? {
		text: 'نعدّ النقرات على واتساب والاتصال والطريق بدون ملفات ارتباط. هل تقبلون أن يضع Google ملف ارتباط لمعرفة الإعلان الذي أوصلكم إلينا؟ محتوى رسائلكم لا يُرسل أبداً.',
		more: 'اعرفوا المزيد', yes: 'قبول', no: 'رفض', label: 'قياس الزيارات', manage: 'إدارة ملفات الارتباط',
	} : {
		text: 'Nous comptons les clics sur WhatsApp, Appeler et Itinéraire sans cookie. Acceptez-vous que Google dépose un cookie pour savoir quelle annonce vous a amené ? Le contenu de vos messages n’est jamais envoyé.',
		more: 'En savoir plus', yes: 'Accepter', no: 'Refuser', label: 'Mesure d’audience', manage: 'Gérer les cookies',
	};

	let on = false;
	const GRANTED = { analytics_storage: 'granted', ad_storage: 'granted', ad_user_data: 'granted' };
	const grant = () => gtag( 'consent', 'update', GRANTED );
	const load = ( accepted ) => {
		if ( on ) return;
		on = true;
		window.dataLayer = window.dataLayer || [];
		window.gtag = function () { dataLayer.push( arguments ); };
		// Consent Mode v2 (advanced): everything denied until "Accepter"; remarketing stays off even then.
		gtag( 'consent', 'default', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' } );
		if ( accepted ) grant();
		gtag( 'js', new Date() );
		gtag( 'set', { page_language: LANG } );
		if ( ID ) gtag( 'config', ID, { anonymize_ip: true, allow_google_signals: false, allow_ad_personalization_signals: false } );
		if ( AW ) gtag( 'config', AW, { allow_ad_personalization_signals: false } );
		const s = document.createElement( 'script' );
		s.async = true;
		s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent( ID || AW );
		document.head.appendChild( s );
	};

	const send = ( name, params ) => {
		if ( ! on ) return;
		if ( ID ) gtag( 'event', name, Object.assign( { page_language: LANG, transport_type: 'beacon' }, params ) );
		if ( AW && LABELS[ name ] ) gtag( 'event', 'conversion', { send_to: AW + '/' + LABELS[ name ], transport_type: 'beacon' } );
	};
	const where = ( el ) => {
		const sec = el.closest( 'section[id], section[aria-labelledby], header, footer, nav, .phonebar' );
		if ( ! sec ) return 'page';
		if ( sec.classList.contains( 'phonebar' ) ) return 'action_bar';
		const name = sec.id || sec.getAttribute( 'aria-labelledby' ) || sec.tagName.toLowerCase();
		return name === 'titre' ? 'hero' : name;
	};

	// One event per contact channel.
	const kind = ( href ) =>
		/wa\.me\//.test( href ) ? 'whatsapp_click' :
		/^tel:/.test( href ) ? 'phone_click' :
		/google\.[a-z.]+\/maps|maps\.app\.goo\.gl/.test( href ) ? 'directions_click' :
		/instagram\.com|facebook\.com|tiktok\.com/.test( href ) ? 'social_click' : null;
	document.addEventListener( 'click', ( e ) => {
		if ( ! on || ! e.target.closest ) return;
		const a = e.target.closest( 'a[href]' );
		if ( a ) {
			if ( a.hasAttribute( 'data-lang-switch' ) ) return send( 'language_switch', { language: a.getAttribute( 'hreflang' ), link_location: where( a ) } );
			if ( a.hasAttribute( 'data-zoom' ) ) return send( 'photo_zoom', { link_location: where( a ) } );
			const ev = kind( a.getAttribute( 'href' ) );
			if ( ev ) send( ev, { link_location: where( a ), link_text: ( a.textContent || '' ).replace( /[\d\s+]{6,}/g, ' ' ).trim().slice( 0, 60 ) } );
			return;
		}
		const tab = e.target.closest( '[role="tab"]' );
		if ( tab ) send( 'lens_explainer', { lens_type: tab.id.replace( 'tab-', '' ) } );
	}, true );

	// Frame finder: which face shape people pick (a list value, never free text).
	document.addEventListener( 'change', ( e ) => {
		if ( e.target.name === 'visage' ) send( 'frame_finder', { face_shape: e.target.value } );
	} );

	// FAQ: which questions people open (tells which worries to answer higher on the page).
	document.addEventListener( 'toggle', ( e ) => {
		const d = e.target;
		if ( d.tagName === 'DETAILS' && d.open ) {
			const q = d.querySelector( 'summary' );
			send( 'faq_open', { question: q ? q.textContent.trim().slice( 0, 90 ) : '' } );
		}
	}, true );

	const banner = () => {
		const b = document.createElement( 'div' );
		b.className = 'consent';
		b.setAttribute( 'role', 'region' );
		b.setAttribute( 'aria-label', TXT.label );
		b.innerHTML = '<p>' + TXT.text + ' <a href="/politique-de-confidentialite/">' + TXT.more + '</a></p>' +
			'<div class="btns"><button type="button" class="btn btn--small" data-c="granted">' + TXT.yes + '</button>' +
			'<button type="button" class="btn btn--small btn--line" data-c="denied">' + TXT.no + '</button></div>';
		b.addEventListener( 'click', ( e ) => {
			const c = e.target.dataset && e.target.dataset.c;
			if ( ! c ) return;
			try { localStorage.setItem( KEY, c ); } catch ( _ ) {}
			b.remove();
			if ( c === 'granted' ) grant();
		} );
		document.body.appendChild( b );
	};

	let saved = null;
	try { saved = localStorage.getItem( KEY ); } catch ( _ ) {}
	load( saved === 'granted' );
	if ( saved !== 'granted' && saved !== 'denied' ) document.addEventListener( 'DOMContentLoaded', banner );

	// "Gérer les cookies" in the footer reopens the choice.
	document.addEventListener( 'DOMContentLoaded', () => {
		const priv = document.querySelector( 'footer a[href*="politique-de-confidentialite"]' );
		if ( ! priv ) return;
		const li = document.createElement( 'li' );
		li.innerHTML = '<a href="#" data-consent-reset>' + TXT.manage + '</a>';
		priv.closest( 'li' ).after( li );
		li.firstChild.addEventListener( 'click', ( e ) => {
			e.preventDefault();
			try { localStorage.removeItem( KEY ); } catch ( _ ) {}
			location.reload();
		} );
	} );
} )();
