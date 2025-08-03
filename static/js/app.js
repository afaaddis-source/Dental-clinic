// Global app functionality
class DentalClinicApp {
  constructor() {
    this.init();
  }

  init() {
    this.setupEventListeners();
    this.initializeTooltips();
    this.setupAjaxDefaults();
  }

  setupEventListeners() {
    // Language switcher
    document.addEventListener('click', (e) => {
      if (e.target.matches('[data-language]')) {
        this.switchLanguage(e.target.dataset.language);
      }
    });

    // Form submissions with loading states
    document.addEventListener('submit', (e) => {
      if (e.target.matches('.ajax-form')) {
        e.preventDefault();
        this.handleAjaxForm(e.target);
      }
    });

    // Patient lookup functionality
    const civilIdInput = document.getElementById('civil_id');
    if (civilIdInput) {
      civilIdInput.addEventListener('blur', this.lookupPatient.bind(this));
    }

    // Date picker for appointments
    const dateInput = document.getElementById('appointment_date');
    if (dateInput) {
      dateInput.addEventListener('change', this.loadAvailableSlots.bind(this));
    }

    // Time slot selection
    document.addEventListener('click', (e) => {
      if (e.target.matches('.time-slot')) {
        this.selectTimeSlot(e.target);
      }
    });
  }

  setupAjaxDefaults() {
    // Set default headers for AJAX requests
    const token = document.querySelector('meta[name="csrf-token"]');
    if (token) {
      window.csrfToken = token.getAttribute('content');
    }
  }

  initializeTooltips() {
    // Initialize Bootstrap tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
      return new bootstrap.Tooltip(tooltipTriggerEl);
    });
  }

  showToast(message, type = 'info') {
    // Create and show toast notification
    const toastContainer = document.getElementById('toast-container') || this.createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
      <div class="d-flex">
        <div class="toast-body">${message}</div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>
    `;
    
    toastContainer.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove toast after it's hidden
    toast.addEventListener('hidden.bs.toast', () => {
      toast.remove();
    });
  }

  createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '1055';
    document.body.appendChild(container);
    return container;
  }

  async lookupPatient() {
    const civilIdInput = document.getElementById('civil_id');
    const civilId = civilIdInput.value.trim();
    
    if (!civilId) return;

    try {
      const response = await fetch(`/api/patient/lookup?civil_id=${encodeURIComponent(civilId)}`);
      const data = await response.json();

      if (data.exists) {
        // Pre-fill patient information
        document.getElementById('full_name').value = data.full_name || '';
        document.getElementById('phone').value = data.phone || '';
        if (data.dob) {
          document.getElementById('dob').value = data.dob;
        }
        if (data.gender) {
          document.getElementById('gender').value = data.gender;
        }
        
        // Hide new patient fields
        const newPatientFields = document.getElementById('new-patient-fields');
        if (newPatientFields) {
          newPatientFields.style.display = 'none';
        }
        
        // Store patient ID for appointment creation
        civilIdInput.dataset.patientId = data.id;
        
        this.showToast('Patient found! Information pre-filled.', 'success');
      } else {
        // Show new patient fields
        const newPatientFields = document.getElementById('new-patient-fields');
        if (newPatientFields) {
          newPatientFields.style.display = 'block';
        }
        
        // Clear pre-filled data
        delete civilIdInput.dataset.patientId;
        document.getElementById('full_name').value = '';
        document.getElementById('phone').value = '';
        
        this.showToast('New patient - please fill in the information below.', 'info');
      }
    } catch (error) {
      console.error('Error looking up patient:', error);
      this.showToast('Error looking up patient information.', 'danger');
    }
  }

  async loadAvailableSlots() {
    const dateInput = document.getElementById('appointment_date');
    const slotsContainer = document.getElementById('time-slots');
    
    if (!dateInput.value || !slotsContainer) return;

    // Show loading
    slotsContainer.innerHTML = '<div class="text-center"><div class="spinner"></div> Loading available slots...</div>';

    try {
      const response = await fetch(`/api/check-availability?date=${dateInput.value}`);
      const data = await response.json();

      if (data.available_slots && data.available_slots.length > 0) {
        slotsContainer.innerHTML = data.available_slots.map(slot => 
          `<div class="time-slot" data-time="${slot}">${slot}</div>`
        ).join('');
      } else {
        slotsContainer.innerHTML = '<div class="alert alert-warning">No available slots for this date.</div>';
      }
    } catch (error) {
      console.error('Error loading slots:', error);
      slotsContainer.innerHTML = '<div class="alert alert-danger">Error loading available slots.</div>';
    }
  }

  selectTimeSlot(slotElement) {
    // Remove previous selection
    document.querySelectorAll('.time-slot').forEach(slot => {
      slot.classList.remove('selected');
    });
    
    // Select clicked slot
    slotElement.classList.add('selected');
    
    // Store selected time
    const selectedTime = slotElement.dataset.time;
    const hiddenInput = document.getElementById('selected_time') || this.createHiddenTimeInput();
    hiddenInput.value = selectedTime;
  }

  createHiddenTimeInput() {
    const input = document.createElement('input');
    input.type = 'hidden';
    input.id = 'selected_time';
    input.name = 'selected_time';
    document.getElementById('booking-form').appendChild(input);
    return input;
  }

  async handleAjaxForm(form) {
    const submitBtn = form.querySelector('[type="submit"]');
    const originalText = submitBtn.textContent;
    
    // Show loading state
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner"></span> Processing...';

    try {
      const formData = new FormData(form);
      const response = await fetch(form.action, {
        method: form.method,
        body: formData
      });

      const result = await response.json();

      if (response.ok) {
        this.showToast(result.message || 'Operation completed successfully!', 'success');
        
        // Handle specific form types
        if (form.id === 'booking-form') {
          window.location.href = `/confirm/${result.id}`;
        } else if (form.classList.contains('modal-form')) {
          // Close modal and refresh page
          const modal = bootstrap.Modal.getInstance(form.closest('.modal'));
          if (modal) modal.hide();
          setTimeout(() => window.location.reload(), 500);
        }
      } else {
        this.showToast(result.error || 'An error occurred.', 'danger');
      }
    } catch (error) {
      console.error('Form submission error:', error);
      this.showToast('Network error. Please try again.', 'danger');
    } finally {
      // Restore button state
      submitBtn.disabled = false;
      submitBtn.textContent = originalText;
    }
  }

  switchLanguage(language) {
    window.location.href = `/set_language/${language}`;
  }

  // Booking form specific functionality
  async submitBooking(event) {
    event.preventDefault();
    
    const form = event.target;
    const civilId = document.getElementById('civil_id').value;
    const patientId = document.getElementById('civil_id').dataset.patientId;
    const selectedDate = document.getElementById('appointment_date').value;
    const selectedTime = document.getElementById('selected_time')?.value;
    const serviceId = document.getElementById('service_id').value;

    if (!selectedTime) {
      this.showToast('Please select a time slot.', 'warning');
      return;
    }

    if (!serviceId) {
      this.showToast('Please select a service.', 'warning');
      return;
    }

    try {
      let finalPatientId = patientId;

      // Create patient if new
      if (!patientId) {
        const patientData = {
          civil_id: civilId,
          full_name: document.getElementById('full_name').value,
          phone: document.getElementById('phone').value,
          dob: document.getElementById('dob').value,
          gender: document.getElementById('gender').value
        };

        const patientResponse = await fetch('/api/patients', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(patientData)
        });

        const patientResult = await patientResponse.json();
        if (!patientResponse.ok) {
          throw new Error(patientResult.error);
        }
        
        finalPatientId = patientResult.id;
      }

      // Create appointment
      const appointmentData = {
        patient_id: finalPatientId,
        service_id: serviceId,
        start: `${selectedDate}T${selectedTime}:00`,
        notes: document.getElementById('notes')?.value || ''
      };

      const appointmentResponse = await fetch('/api/appointments', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(appointmentData)
      });

      const appointmentResult = await appointmentResponse.json();
      if (!appointmentResponse.ok) {
        throw new Error(appointmentResult.error);
      }

      // Redirect to confirmation
      window.location.href = `/confirm/${appointmentResult.id}`;

    } catch (error) {
      console.error('Booking error:', error);
      this.showToast(error.message || 'Error creating appointment.', 'danger');
    }
  }

  // Finance dashboard functionality
  initializeCharts() {
    const revenueChart = document.getElementById('revenueChart');
    if (revenueChart && window.Chart) {
      this.createRevenueChart(revenueChart);
    }
  }

  createRevenueChart(canvas) {
    const monthlyData = JSON.parse(canvas.dataset.monthlyRevenue || '[]');
    
    const ctx = canvas.getContext('2d');
    new Chart(ctx, {
      type: 'line',
      data: {
        labels: monthlyData.map(item => item.month),
        datasets: [{
          label: 'Monthly Revenue',
          data: monthlyData.map(item => item.revenue),
          borderColor: 'var(--primary)',
          backgroundColor: 'rgba(0, 102, 204, 0.1)',
          tension: 0.4
        }]
      },
      options: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              callback: function(value) {
                return '$' + value;
              }
            }
          }
        }
      }
    });
  }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  window.dentalApp = new DentalClinicApp();
  
  // Initialize charts if on finance page
  if (document.getElementById('revenueChart')) {
    window.dentalApp.initializeCharts();
  }
});

// Booking form handler
document.addEventListener('DOMContentLoaded', () => {
  const bookingForm = document.getElementById('booking-form');
  if (bookingForm) {
    bookingForm.addEventListener('submit', (e) => {
      window.dentalApp.submitBooking(e);
    });
  }
});
