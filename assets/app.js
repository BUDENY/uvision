/* UVISION landing page: progressive enhancement only. Stores and sends nothing (measurement, if enabled, lives in track.js). */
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
				li.setAttribute( 'aria-label', `${ shapes[ li.dataset.shape ] }${ match ? ' : conseillée' : '' }` );
			} );
			const names = rec.shapes.map( ( s ) => shapes[ s ].toLowerCase() );
			advice.textContent = `${ rec.text } Formes conseillées : ${ names.join( ', ' ) }.`;
			cta.href = wa( `Bonjour UVISION, j’ai un visage ${ rec.name.toLowerCase() }. Je cherche une monture ${ names.join( ' ou ' ) }, de couleur ${ colours[ colour ].toLowerCase() }. Quels modèles avez-vous ?` );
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
			b.textContent = on ? 'Revenir à l’intérieur' : 'Sortir au soleil';
			demo.classList.toggle( 'is-sun', on );
		} ) );
		$$( '[data-glare]' ).forEach( ( b ) => b.addEventListener( 'click', () => {
			const on = b.getAttribute( 'aria-pressed' ) !== 'true';
			b.setAttribute( 'aria-pressed', String( on ) );
			b.textContent = on ? 'Remettre les reflets' : 'Retirer les reflets';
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
			const text = `Bonjour UVISION, ${ need }.${ when ? ` Je pense passer au magasin ${ when }.` : '' }`;
			preview.textContent = text;
			cta.href = wa( text );
		};
		builder.addEventListener( 'change', update );
		update();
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
