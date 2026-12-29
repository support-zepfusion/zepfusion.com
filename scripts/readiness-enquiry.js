/* Preselect enquiry context; existing form validation and submission stay unchanged. */
(function () {
  var enquiry = new URLSearchParams(window.location.search).get('enquiry');
  var contexts = {
    'ai-readiness': {
      need: 'AI Readiness Assessment',
      prompt: 'Describe one workflow, the current challenge, the systems involved, and the outcome you want.'
    },
    'erp': {
      need: 'ERP / SAP Implementation',
      prompt: 'Tell us about your current ERP or accounting system (for example Tally, SAP or spreadsheets), the processes you want to improve, and whether you would like an ERP demo or an ERP readiness assessment.'
    },
    'document-management': {
      need: 'Document Management',
      prompt: 'Tell us about your organisation, roughly how many staff use documents, where files are stored today (for example Google Workspace or Microsoft 365), and which review or approval steps you want to improve.'
    },
    'web-content-management': {
      need: 'Web Content Management',
      prompt: 'Tell us how many websites you manage, how many editors and approvers are involved, and what you use for web content or your intranet today.'
    },
    'zepfusion-vision': {
      need: 'Computer Vision / Zepfusion Vision',
      prompt: 'Tell us about your site, the CCTV cameras already installed, and the vehicle or safety events you would like alerts for.'
    },
    'hospital-vision': {
      need: 'Hospital Visitor & Access Management',
      prompt: 'Tell us about your hospital, the entrances and areas you want to manage, and how visitor and inpatient passes are handled today. Please do not include patient information.'
    },
    'labs': {
      need: 'AI Proof of Concept / Zepfusion Labs',
      prompt: 'Describe the site, process or content workflow you would like to explore with a focused AI pilot, and what a useful result would look like.'
    },
    'rare-earth-pilot': {
      need: 'Rare Earth Supply-Chain Pilot',
      prompt: 'Tell us your role (buyer, supplier, laboratory, or technical partner), material category, and the workflow challenge. Please do not include confidential reports.'
    }
  };
  if (!Object.prototype.hasOwnProperty.call(contexts, enquiry)) return;
  var context = contexts[enquiry];
  var need = document.getElementById('zf-enquiry-tech');
  var source = document.querySelector('#zf-enquiry-form input[name="source"]');
  var message = document.getElementById('zf-enquiry-message');
  if (need && !need.value) need.value = context.need;
  if (source) source.value = enquiry;
  if (message) message.placeholder = context.prompt;
})();
