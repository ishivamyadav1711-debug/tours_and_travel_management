document.addEventListener('DOMContentLoaded', () => {
  // Sidebar Toggle functionality
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');
  const toggleBtn = document.getElementById('sidebarToggle');
  
  if (toggleBtn) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('open');
      overlay.classList.toggle('show');
    });
  }
  
  if (overlay) {
    overlay.addEventListener('click', () => {
      sidebar.classList.remove('open');
      overlay.classList.remove('show');
    });
  }

  // Global Quick Search Shortcut (Ctrl+K or Cmd+K)
  const globalSearch = document.getElementById('globalSearch');
  if (globalSearch) {
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        globalSearch.focus();
      }
    });
  }

  // Auto-hide alerts/toasts after 5 seconds
  setTimeout(() => {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent), .toast');
    alerts.forEach(alert => {
      if(alert.classList.contains('toast')) {
        const bsToast = bootstrap.Toast.getInstance(alert);
        if(bsToast) bsToast.hide();
      } else {
        const bsAlert = new bootstrap.Alert(alert);
        bsAlert.close();
      }
    });
  }, 5000);

  // Initialize Bootstrap tooltips
  const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));
});
