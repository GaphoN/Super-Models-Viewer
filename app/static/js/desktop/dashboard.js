// Dashboard функции для десктопа

function deleteAsset(assetId) {
    if (confirm('Вы уверены, что хотите удалить этот ассет?')) {
        // Используем fetch API вместо формы
        fetch(`/assets/asset/${assetId}/delete`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                // CSRF можно передать в заголовке
                'X-CSRFToken': document.querySelector('meta[name="csrf-token"]')?.content || ''
            }
        })
        .then(response => {
            if (response.ok) {
                window.location.reload();
            } else {
                alert('Ошибка при удалении');
            }
        });
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Ссылка скопирована!');
    });
}

// Контекстное меню
let contextMenu = null;

document.addEventListener('contextmenu', (e) => {
    const assetRow = e.target.closest('tr[data-asset-id]');
    if (assetRow) {
        e.preventDefault();
        showContextMenu(e.clientX, e.clientY, assetRow.dataset.assetId);
    }
});

function showContextMenu(x, y, assetId) {
    hideContextMenu();

    contextMenu = document.createElement('div');
    contextMenu.className = 'context-menu';
    contextMenu.innerHTML = `
        <div class="context-menu-item" onclick="window.location.href='/assets/asset/${assetId}'">
            <i class="bi bi-eye"></i> Просмотр
        </div>
        <div class="context-menu-item" onclick="window.location.href='/ar/viewer/${assetId}'">
            <i class="bi bi-camera"></i> AR-просмотр
        </div>
        <div class="context-menu-item" onclick="window.location.href='/assets/asset/${assetId}/download'">
            <i class="bi bi-download"></i> Скачать
        </div>
        <hr>
        <div class="context-menu-item danger" onclick="deleteAsset(${assetId})">
            <i class="bi bi-trash"></i> Удалить
        </div>
    `;

    contextMenu.style.left = x + 'px';
    contextMenu.style.top = y + 'px';
    document.body.appendChild(contextMenu);

    setTimeout(() => {
        document.addEventListener('click', hideContextMenu);
    }, 100);
}

function hideContextMenu() {
    if (contextMenu) {
        contextMenu.remove();
        contextMenu = null;
        document.removeEventListener('click', hideContextMenu);
    }
}