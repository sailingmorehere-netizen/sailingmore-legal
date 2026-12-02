"""Les vingt icônes D5 (tracés validés, viewBox 24, d'après sailingmore-designs/work/icones_def.py).

Une seule origine ; le sprite est émis par site_blocks.entete_site(), une fois par page."""

ICONES = {
    'voilier': '<path d="M12 4v12"/><path d="M13 6.5 18.5 15H13z"/><path d="M11 8 6 15h5z"/><path d="M3.5 15.5h17l-2.2 3.5H5.7z"/>',
    'ancre': '<circle cx="12" cy="4.6" r="1.9"/><path d="M12 6.5V19"/><path d="M8.2 9.4h7.6"/><path d="M4.2 14.2a8 8 0 0 0 15.6 0"/><path d="M4.2 14.2 2.5 12.6M4.2 14.2l2.4-.4M19.8 14.2l1.7-1.6M19.8 14.2l-2.4-.4"/>',
    'barre': '<circle cx="12" cy="12" r="7.2"/><circle cx="12" cy="12" r="2.1"/><path d="M12 4.8v3.4M12 15.8v3.4M4.8 12h3.4M15.8 12h3.4M6.9 6.9l2.4 2.4M14.7 14.7l2.4 2.4M17.1 6.9l-2.4 2.4M9.3 14.7l-2.4 2.4"/>',
    'bouee': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.4"/><path d="M7.6 7.6l2.4 2.4M14 14l2.4 2.4M16.4 7.6 14 10M10 14l-2.4 2.4"/>',
    'fanion': '<path d="M5 21V3.5"/><path d="M5 4.5h12.5l-3.6 4.6 3.6 4.6H5z"/>',
    'calendrier': '<rect x="3.8" y="5.8" width="16.4" height="14.4" rx="1.6"/><path d="M3.8 10.4h16.4"/><path d="M8.2 3.4v4M15.8 3.4v4"/><path d="M8.2 14.6h2.6M13.2 14.6h2.6"/>',
    'carte': '<path d="M12 21s7-6.3 7-11.2A7 7 0 1 0 5 9.8C5 14.7 12 21 12 21z"/><circle cx="12" cy="9.6" r="2.5"/>',
    'livre': '<path d="M4.2 5.6A2.6 2.6 0 0 1 6.8 3H19v15.2H7a2.8 2.8 0 0 0-2.8 2.8z"/><path d="M4.2 5.6v15.4"/><path d="M8.4 7.6h6.8M8.4 11h4.8"/>',
    'note': '<circle cx="8.6" cy="17.4" r="2.4"/><circle cx="16.6" cy="15.6" r="2.4"/><path d="M11 17.4V7.2l8-1.6v10"/>',
    'lexique': '<path d="M4.4 19.6 9.6 4.4h2.2l5.2 15.2"/><path d="M6.6 14.6h8.2"/><path d="M17.4 8.4h3.2M19 6.8v3.2"/>',
    'loupe': '<circle cx="10.8" cy="10.8" r="6.6"/><path d="M15.7 15.7 20.4 20.4"/>',
    'prix': '<path d="M3.4 12.2 12 3.6h7.2a1.2 1.2 0 0 1 1.2 1.2V12l-8.6 8.6z"/><circle cx="16.2" cy="7.8" r="1.5"/>',
    'horloge': '<circle cx="12" cy="12" r="8.2"/><path d="M12 7.4V12l3.2 2"/>',
    'niveau': '<path d="M4.6 19.4v-4M9.5 19.4v-7.4M14.4 19.4V8M19.3 19.4V4.6"/>',
    'fleche': '<path d="M4.6 12h14.2M13.4 6.6 19.4 12l-6 5.4"/>',
    'alerte': '<path d="M12 4.6 21 19.4H3L12 4.6Z"/><path d="M12 10v4.1"/><path d="M12 16.9h.01"/>',
    'ecole': '<path d="M3.8 20.4V10.6L12 4.4l8.2 6.2v9.8"/><path d="M9.4 20.4v-5.6h5.2v5.6"/><path d="M12 4.4V1.6"/>',
    'vent': '<path d="M3.6 8.6h9.8a2.6 2.6 0 1 0-2.6-2.6"/><path d="M3.6 13.2h13a2.6 2.6 0 1 1-2.6 2.6"/><path d="M3.6 17.8h6.2"/>',
    'gilet': '<path d="M8.4 3.6h7.2l2.6 4.6v11.6h-3.4v-5.4h-5.6v5.4H5.8V8.2z"/><path d="M10.4 3.6v5.2M13.6 3.6v5.2"/>',
    'partager': '<circle cx="17.6" cy="5.6" r="2.6"/><circle cx="6.4" cy="12" r="2.6"/><circle cx="17.6" cy="18.4" r="2.6"/><path d="M8.8 10.7 15.3 6.9M8.8 13.3l6.5 3.8"/>',
}
