// ===== Modal de Adicionar =====
const openAdd = document.querySelector("#abrir-modal");
const closeAdd = document.querySelector("#fechar-modal");
const modalAdd = document.querySelector("#modal");
const fadeAdd = document.querySelector("#fade");

const toggleModal = () => { 
    [modalAdd, fadeAdd].forEach((el) => el.classList.toggle("hide")); 
}; 

[openAdd, closeAdd, fadeAdd].forEach((el) => { 
    el.addEventListener("click", () => toggleModal());
});


// ===== Modal de Ver e Editar =====
const fadeVer = document.getElementById('fade-ver');
const fadeEdit = document.getElementById('fade-edit');
const modalVer = document.getElementById('modal-ver');
const modalEditar = document.getElementById('modal-editar');

// Abrir modal de "Ver"
document.querySelectorAll('.ver-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.getElementById('ver-titulo').textContent = btn.dataset.titulo;
    document.getElementById('ver-relatorio').textContent = btn.dataset.relatorio;
    fadeVer.classList.remove('hide');
    modalVer.classList.remove('hide');
  });
});

// Abrir modal de "Editar"
document.querySelectorAll('.editar-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.getElementById('edit-titulo').value = btn.dataset.titulo;
    document.getElementById('edit-relatorio').value = btn.dataset.relatorio;
    document.getElementById('form-editar').action = `/atualizarRel/${btn.dataset.id}`;
    fadeEdit.classList.remove('hide');
    modalEditar.classList.remove('hide');
  });
});

// Fechar modais
document.getElementById('fechar-ver').addEventListener('click', () => {
  fadeVer.classList.add('hide');
  modalVer.classList.add('hide');
});
fadeVer.addEventListener('click', () => {
  fadeVer.classList.add('hide');
  modalVer.classList.add('hide');
});

document.getElementById('fechar-editar').addEventListener('click', () => {
  fadeEdit.classList.add('hide');
  modalEditar.classList.add('hide');
});
fadeEdit.addEventListener('click', () => {
  fadeEdit.classList.add('hide');
  modalEditar.classList.add('hide');
});


// ===== Função Search =====
function searchTable() {
    const query = document.getElementById('search-box').value.toLowerCase();
    const rows = document.querySelectorAll('#access-table tbody tr');

    rows.forEach(row => {
        const loginCell = row.cells[0].textContent.toLowerCase();

        if (loginCell.includes(query)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}