// Связывает действия со страницей с её Markdown-копией, ссылку на которую sphinx-llm добавляет в <head>.
(function () {
    const link = document.querySelector('link[rel="alternate"][type="text/markdown"]');
    const actions = document.querySelector('.page-actions');
    if (!link || !actions) {
        return;
    }

    const markdownUrl = new URL(link.getAttribute('href'), location.href).href;
    const question = encodeURIComponent(`Прочитай ${markdownUrl}, я буду задавать вопросы об этой странице.`);
    actions.querySelector('.view-markdown').href = markdownUrl;
    actions.querySelector('.open-chatgpt').href = `https://chatgpt.com/?q=${question}`;
    actions.querySelector('.open-claude').href = `https://claude.ai/new?q=${question}`;

    // Safari пишет в буфер обмена только синхронно внутри клика, поэтому загрузка передаётся промисом.
    let markdown = null;
    function fetchMarkdown() {
        markdown ??= fetch(markdownUrl).then((response) => (response.ok ? response.text() : Promise.reject(response.status)));
        return markdown;
    }

    const button = actions.querySelector('.copy-page');
    const label = button.querySelector('span');
    button.addEventListener('click', () => {
        const blob = fetchMarkdown().then((text) => new Blob([text], {type: 'text/plain'}));
        navigator.clipboard.write([new ClipboardItem({'text/plain': blob})]).then(
            () => {
                label.textContent = 'Скопировано';
                setTimeout(() => { label.textContent = 'Копировать'; }, 2000);
            },
            () => { window.open(markdownUrl, '_blank', 'noopener'); },
        );
    });

    actions.hidden = false;
})();
