/* voir.ma audience measurement (GA4). Loads Google only after the visitor clicks "Accepter".
   Sends click events only: never message text, phone numbers or any form content. */
( () => {
	'use strict';
	const me = document.currentScript;
	const ID = me && me.dataset.ga;
	const KEY = 'voirma-consent';
	if ( ! ID ) return;

	let on = false;
	const load = () => {
		if ( on ) return;
		on = true;
		window.dataLayer = window.dataLayer || [];
		window.gtag = function () { dataLayer.push( arguments ); };
		gtag( 'js', new Date() );
		gtag( 'config', ID, { anonymize_ip: true } );
		const s = document.createElement( 'script' );
		s.async = true;
		s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent( ID );
		document.head.appendChild( s );
	};

	// One event per contact channel; "where" = the section the click came from.
	const kind = ( href ) =>
		/wa\.me\//.test( href ) ? 'whatsapp_click' :
		/^tel:/.test( href ) ? 'phone_click' :
		/google\.[a-z.]+\/maps|maps\.app\.goo\.gl/.test( href ) ? 'directions_click' :
		/instagram\.com|facebook\.com|tiktok\.com/.test( href ) ? 'social_click' : null;
	document.addEventListener( 'click', ( e ) => {
		const a = e.target.closest && e.target.closest( 'a[href]' );
		if ( ! on || ! a ) return;
		const ev = kind( a.getAttribute( 'href' ) );
		if ( ! ev ) return;
		const sec = a.closest( 'section[id], section[aria-labelledby], header, footer, nav' );
		gtag( 'event', ev, {
			link_location: sec ? ( sec.id || sec.getAttribute( 'aria-labelledby' ) || sec.tagName.toLowerCase() ) : 'page',
			link_text: ( a.textContent || '' ).trim().slice( 0, 60 ),
		} );
	}, true );

	const banner = () => {
		const b = document.createElement( 'div' );
		b.className = 'consent';
		b.setAttribute( 'role', 'region' );
		b.setAttribute( 'aria-label', 'Mesure d’audience' );
		b.innerHTML = '<p>Nous aimerions mesurer les visites et les clics (WhatsApp, appel, itinéraire) avec Google Analytics pour améliorer le site. Le contenu de vos messages n’est jamais envoyé. <a href="/politique-de-confidentialite/">En savoir plus</a></p>' +
			'<div class="btns"><button type="button" class="btn btn--small" data-c="granted">Accepter</button>' +
			'<button type="button" class="btn btn--small btn--line" data-c="denied">Refuser</button></div>';
		b.addEventListener( 'click', ( e ) => {
			const c = e.target.dataset && e.target.dataset.c;
			if ( ! c ) return;
			try { localStorage.setItem( KEY, c ); } catch ( _ ) {}
			b.remove();
			if ( c === 'granted' ) load();
		} );
		document.body.appendChild( b );
	};

	let saved = null;
	try { saved = localStorage.getItem( KEY ); } catch ( _ ) {}
	if ( saved === 'granted' ) load();
	else if ( saved !== 'denied' ) document.addEventListener( 'DOMContentLoaded', banner );

	// "Gérer les cookies" in the footer reopens the choice.
	document.addEventListener( 'DOMContentLoaded', () => {
		const priv = document.querySelector( 'footer a[href*="politique-de-confidentialite"]' );
		if ( ! priv ) return;
		const li = document.createElement( 'li' );
		li.innerHTML = '<a href="#" data-consent-reset>Gérer les cookies</a>';
		priv.closest( 'li' ).after( li );
		li.firstChild.addEventListener( 'click', ( e ) => {
			e.preventDefault();
			try { localStorage.removeItem( KEY ); } catch ( _ ) {}
			if ( on ) location.reload(); else if ( ! document.querySelector( '.consent' ) ) banner();
		} );
	} );
} )();
