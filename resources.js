// Set a resource URL when its public release is available.
const resources = [
  {id: 'paper-link', url: 'https://arxiv.org/abs/2612.14575', label: 'arXiv:2612.14575'},
  {id: 'github-link', url: 'https://github.com/River-Zhang/cvi-base-harness', label: 'GitHub'},
  {id: 'hf-link', url: 'https://huggingface.co/datasets/RiverZ/CVI-Bench', label: 'Hugging Face'},
];
for (const resource of resources) {
  if (resource.url.startsWith('https://')) {
    const link = document.getElementById(resource.id);
    link.href = resource.url;
    link.target = '_blank';
    link.rel = 'noopener';
    link.removeAttribute('aria-disabled');
    link.querySelector('small').textContent = resource.label;
  }
}
