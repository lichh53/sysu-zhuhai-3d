const paths={
 map:'M3 5 9 2 15 5 21 2V19L15 22 9 19 3 22ZM9 2V19M15 5V22',
 swap:'M7 20V4L3 8M17 4V20L21 16',
 photo:'M4 4h16q2 0 2 2v12q0 2-2 2H4q-2 0-2-2V6q0-2 2-2Zm-2 12 6-6 8 9m-2-4 3-3 5 5M17 8a1 1 0 1 1-2 0 1 1 0 1 1 2 0',
 cube:'M12 2 2.8 7.2v9.6L12 22l9.2-5.2V7.2L12 2Zm0 20V12M3 7.3l9 4.7 9-4.7M7 5l9 5v4',
 walk:'M15 4a1.6 1.6 0 1 1-3.2 0A1.6 1.6 0 1 1 15 4ZM6 12l1.4-3 4.5-2 3.1 4 4 1m-7-5-2 7 4.5 2.4L16 22m-6.2-8.1-1.6 5L5 21',
 film:'M5 3.5h14q2 0 2 2v13q0 2-2 2H5q-2 0-2-2v-13q0-2 2-2ZM10 8l6 4-6 4Z',
 help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM9 9a3 3 0 1 1 4.5 2.6Q12 12.5 12 14m0 3v.35',
 github:'M8 21v-3Q2 17 2 11q0-3 2-5l.2-4L8 4q4-1 8 0l3.8-2 .2 4q2 2 2 5 0 6-6 7v3M8 20q-3 1-4-1L2 17',
 full:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',plus:'M5 12h14M12 5v14',minus:'M5 12h14',
 reset:'M4 10a8 8 0 1 1 1 7M4 4v6h6',
 pin:'M12 22S4.5 15 4.5 9.5a7.5 7.5 0 1 1 15 0C19.5 15 12 22 12 22ZM15 9.5a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
 sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
 tree:'M12 22v-5m0-15L5 12h3l-4 6h16l-4-6h3L12 2Z',left:'m15 6-6 6 6 6',right:'m9 6 6 6-6 6',
 down:'m6 9 6 6 6-6',close:'M6 6l12 12M18 6 6 18',grid:'M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z'
}
for(const icon of document.querySelectorAll('[data-ico]')){
 icon.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+paths[icon.dataset.ico]+'"/></svg>'
}
