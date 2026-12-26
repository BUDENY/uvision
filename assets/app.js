/* UVISION site: progressive enhancement only. Sends nothing; stores only the language you pick (measurement, if enabled, lives in track.js).
   Every visible text comes from the page (data-* attributes), so this file serves the French and Arabic pages alike. */
( () => {
	'use strict';
	const $ = ( s, r = document ) => r.querySelector( s );
	const $$ = ( s, r = document ) => [ ...r.querySelectorAll( s ) ];
	const root = document.documentElement;
	const WA = root.dataset.wa;
	const wa = ( text ) => `https://wa.me/${ WA }?text=${ encodeURIComponent( text ) }`;
	root.classList.add( 'js' );

	/* Frame finder: face shape → matching frame shapes, recolourable. */
	const finder = $( '[data-finder]' );
	if ( finder ) {
		const faces = JSON.parse( finder.dataset.faces );
		const shapes = JSON.parse( finder.dataset.shapes );
		const colours = JSON.parse( finder.dataset.colours );
		const t = JSON.parse( finder.dataset.t );
		const low = finder.dataset.lower === '1' ? ( s ) => s.toLowerCase() : ( s ) => s;
		const list = $( '[data-shape-list]', finder );
		const advice = $( '[data-advice]', finder );
		const cta = $( '[data-finder-cta]', finder );
		finder.hidden = false;
		const fallback = $( '[data-finder-fallback]' );
		if ( fallback ) {
			fallback.hidden = true;
		}
		const update = () => {
			const face = $( 'input[name="visage"]:checked', finder ).value;
			const colour = $( 'input[name="couleur"]:checked', finder ).value;
			const rec = faces[ face ];
			list.dataset.colour = colour;
			$$( '.shape', list ).forEach( ( li ) => {
				const match = rec.shapes.includes( li.dataset.shape );
				li.classList.toggle( 'is-match', match );
				li.setAttribute( 'aria-label', `${ shapes[ li.dataset.shape ] }${ match ? t.f_match : '' }` );
			} );
			const names = rec.shapes.map( ( s ) => low( shapes[ s ] ) );
			advice.textContent = `${ rec.text } ${ t.f_shapes }${ names.join( t.f_sep ) }.`;
			cta.href = wa( t.f_msg.replace( '{face}', low( rec.name ) ).replace( '{shapes}', names.join( t.f_or ) ).replace( '{colour}', low( colours[ colour ] ) ) );
		};
		finder.addEventListener( 'change', update );
		update();
	}

	/* Lens explainer: accessible tabs + animated lens. */
	const tablist = $( '[data-tabs]' );
	const demo = $( '[data-demo-box]' );
	if ( tablist && demo ) {
		tablist.hidden = false;
		const tabs = $$( '[role="tab"]', tablist );
		const select = ( tab, focus ) => {
			tabs.forEach( ( t ) => {
				const on = t === tab;
				t.setAttribute( 'aria-selected', String( on ) );
				t.tabIndex = on ? 0 : -1;
				const panel = document.getElementById( t.getAttribute( 'aria-controls' ) );
				panel.toggleAttribute( 'data-hidden', ! on );
			} );
			demo.dataset.mode = tab.dataset.demo;
			demo.classList.remove( 'is-sun', 'no-glare' );
			$$( '[data-sun], [data-glare]' ).forEach( ( b ) => b.setAttribute( 'aria-pressed', 'false' ) );
			if ( focus ) {
				tab.focus();
			}
		};
		tabs.forEach( ( t, i ) => {
			t.addEventListener( 'click', () => select( t ) );
			t.addEventListener( 'keydown', ( e ) => {
				const keys = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 };
				if ( e.key in keys ) {
					e.preventDefault();
					select( tabs[ ( keys[ e.key ] + tabs.length ) % tabs.length ], true );
				}
			} );
		} );
		$$( '[data-sun]' ).forEach( ( b ) => b.addEventListener( 'click', () => {
			const on = b.getAttribute( 'aria-pressed' ) !== 'true';
			b.setAttribute( 'aria-pressed', String( on ) );
			b.textContent = on ? b.dataset.on : b.dataset.off;
			demo.classList.toggle( 'is-sun', on );
		} ) );
		$$( '[data-glare]' ).forEach( ( b ) => b.addEventListener( 'click', () => {
			const on = b.getAttribute( 'aria-pressed' ) !== 'true';
			b.setAttribute( 'aria-pressed', String( on ) );
			b.textContent = on ? b.dataset.on : b.dataset.off;
			demo.classList.toggle( 'no-glare', on );
		} ) );
		select( tabs[ 0 ] );
	}

	/* WhatsApp message builder. */
	const builder = $( '[data-builder]' );
	if ( builder ) {
		const preview = $( '[data-preview]', builder );
		const cta = $( '[data-builder-cta]', builder );
		const update = () => {
			const need = $( 'input[name="besoin"]:checked', builder ).value;
			const when = $( '[data-when]', builder ).value;
			const text = builder.dataset.msg.replace( '{need}', need ) + ( when ? builder.dataset.msgWhen.replace( '{when}', when ) : '' );
			preview.textContent = text;
			cta.href = wa( text );
		};
		builder.addEventListener( 'change', update );
		update();
	}

	/* Ad page: keep the bottom bar away while the offer's own button is on screen */
	const offerCta = $( '.offer__card .btn--wa' );
	const adBar = $( '.ad .phonebar' );
	if ( offerCta && adBar && 'IntersectionObserver' in window ) {
		new IntersectionObserver( ( [ e ] ) => adBar.classList.toggle( 'is-away', e.isIntersecting ) ).observe( offerCta );
	}

	/* Open-now status (shop time zone), next to the WhatsApp / call buttons. Hours come from build.py. */
	const statusEls = $$( '[data-open-status]' );
	if ( statusEls.length && root.dataset.hours ) {
		const hours = JSON.parse( root.dataset.hours ); // Monday … Sunday: [[open, close], …]
		const words = JSON.parse( root.dataset.status );
		const toMin = ( t ) => {
			const [ h, m ] = t.split( ':' );
			return Number( h ) * 60 + Number( m );
		};
		const now = () => {
			const parts = new Intl.DateTimeFormat( 'en-GB', { timeZone: 'Africa/Casablanca', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' } ).formatToParts( new Date() );
			const get = ( type ) => parts.find( ( x ) => x.type === type ).value;
			return { day: [ 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun' ].indexOf( get( 'weekday' ) ), min: ( Number( get( 'hour' ) ) % 24 ) * 60 + Number( get( 'minute' ) ) };
		};
		const render = () => {
			const { day, min } = now();
			if ( day < 0 ) {
				return;
			}
			let state = 'closed';
			let text = '';
			const current = hours[ day ].find( ( [ a, b ] ) => min >= toMin( a ) && min < toMin( b ) );
			if ( current ) {
				state = toMin( current[ 1 ] ) - min <= 30 ? 'soon' : 'open';
				text = words[ state ].replace( '{t}', current[ 1 ] );
			} else {
				for ( let i = 0; i < 8 && ! text; i++ ) {
					const d = ( day + i ) % 7;
					const next = hours[ d ].find( ( [ a ] ) => i > 0 || toMin( a ) > min );
					if ( next ) {
						const label = i === 0 ? words.today : ( i === 1 ? words.tomorrow : words.days[ d ] );
						text = words.closed.replace( '{d}', label ).replace( '{t}', next[ 0 ] );
					}
				}
			}
			statusEls.forEach( ( el ) => {
				el.textContent = text;
				el.dataset.state = state;
				el.hidden = ! text;
			} );
		};
		render();
		setInterval( render, 60000 );
	}

	/* Language: remember the visitor's choice; on the home page, open their language directly. */
	const LANG_KEY = 'voirma-lang';
	$$( '[data-lang-switch]' ).forEach( ( a ) => a.addEventListener( 'click', () => {
		try { localStorage.setItem( LANG_KEY, a.getAttribute( 'hreflang' ).slice( 0, 2 ) ); } catch ( _ ) {}
	} ) );
	if ( root.dataset.home ) {
		let chosen = null;
		try { chosen = localStorage.getItem( LANG_KEY ); } catch ( _ ) {}
		const other = $( '[data-lang-switch]' );
		if ( chosen && other && chosen !== root.dataset.home && other.getAttribute( 'hreflang' ).startsWith( chosen ) ) {
			location.replace( other.href.split( /[?#]/ )[ 0 ] + location.search + location.hash );
		}
	}

	/* Frames draw themselves in when they scroll into view (decorative; skipped under reduced motion). */
	const drawables = $$( '.draw' );
	const calm = window.matchMedia( '(prefers-reduced-motion: reduce)' );
	if ( drawables.length && ! calm.matches && 'IntersectionObserver' in window ) {
		root.classList.add( 'can-draw' );
		const io = new IntersectionObserver( ( entries ) => entries.forEach( ( e ) => {
			if ( e.isIntersecting ) {
				e.target.classList.add( 'is-drawn' );
				io.unobserve( e.target );
			}
		} ), { rootMargin: '0px 0px -10% 0px' } );
		drawables.forEach( ( el ) => io.observe( el ) );
	}

	/* Store map: Google loads only after a click (privacy page promises no third-party cookies before that). */
	$$( '[data-map]' ).forEach( ( box ) => $( '[data-map-load]', box ).addEventListener( 'click', ( e ) => {
		e.preventDefault();
		const frame = document.createElement( 'iframe' );
		frame.src = box.dataset.map;
		frame.title = box.dataset.title;
		frame.allowFullscreen = true;
		box.classList.add( 'map--on' );
		box.replaceChildren( frame );
		frame.focus();
	} ) );

	/* Store photos: open full size in a dialog. */
	const dialog = $( '[data-zoom-dialog]' );
	if ( dialog && typeof dialog.showModal === 'function' ) {
		const slot = $( '[data-zoom-slot]', dialog );
		$$( '[data-zoom]' ).forEach( ( link ) => link.addEventListener( 'click', ( e ) => {
			e.preventDefault();
			const source = $( 'img', link );
			const img = document.createElement( 'img' );
			img.src = link.href;
			img.alt = link.dataset.alt;
			img.width = source.width;
			img.height = source.height;
			slot.replaceChildren( img );
			dialog.showModal();
		} ) );
		dialog.addEventListener( 'close', () => slot.replaceChildren() );
		dialog.addEventListener( 'click', ( e ) => {
			if ( e.target === dialog ) {
				dialog.close();
			}
		} );
	}
} )();
