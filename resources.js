// Add the public arXiv URL once the preprint has an identifier.
const paperURL = '';
if (paperURL.startsWith('https://')) {
  const paper = document.getElementById('paper-link');
  paper.href = paperURL;
  paper.target = '_blank';
  paper.rel = 'noopener';
  paper.removeAttribute('aria-disabled');
  paper.querySelector('small').textContent = 'arXiv';
}
