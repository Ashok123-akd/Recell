(function () {
  function startReCellChat() {
    var widget = document.querySelector('[data-chat-widget]');
    var panel = document.getElementById('recell-chat-panel');
    var messages = document.querySelector('[data-chat-messages]');
    var form = document.querySelector('[data-chat-form]');
    if (!widget || !panel || !messages || !form) return;

    var auth = widget.getAttribute('data-authenticated') === 'true';
    var links = {
      browse: widget.getAttribute('data-browse-url'),
      sell: widget.getAttribute('data-sell-url'),
      contact: widget.getAttribute('data-contact-url'),
      specs: 'https://www.gsmarena.com',
      reviews: 'https://www.youtube.com/results?search_query=phone+review'
    };

    var initialMessage = widget.getAttribute('data-initial-message') || (auth ? 'Hey there! I’m ReCell’s assistant. Ask me about your orders, listings, or any phone question.' : 'Hi! I’m the ReCell assistant. Ask me about phones, selling, payments, or delivery and I’ll explain it clearly.');
    messages.innerHTML = '<div class="chat-bubble chat-bubble-agent">' + initialMessage + '</div>';

    function buildQuickActions() {
      var container = document.querySelector('[data-chat-actions]');
      if (!container) return;
      container.innerHTML = '';
      var items = auth
        ? [
            { intent: 'chat', label: 'Let’s chat' },
            { intent: 'buy', label: 'Browse phones' },
            { intent: 'sell', label: 'Sell a phone' },
            { intent: 'support', label: 'Need help' }
          ]
        : [
            { intent: 'buy', label: 'Browse phones' },
            { intent: 'sell', label: 'How to sell' },
            { intent: 'payment', label: 'Payment help' },
            { intent: 'support', label: 'Delivery questions' }
          ];
      items.forEach(function (item) {
        var button = document.createElement('button');
        button.type = 'button';
        button.setAttribute('data-chat-intent', item.intent);
        button.textContent = item.label;
        container.appendChild(button);
      });
    }

    function addMessage(content, kind) {
      var bubble = document.createElement('div');
      bubble.className = 'chat-bubble chat-bubble-' + kind;
      bubble.innerHTML = content;
      messages.appendChild(bubble);
      messages.scrollTop = messages.scrollHeight;
    }

    function chooseIntent(text) {
      var value = text.toLowerCase();
      if (value.indexOf('spec') !== -1 || value.indexOf('details') !== -1 || value.indexOf('specs') !== -1) return 'specs';
      if (value.indexOf('review') !== -1 || value.indexOf('rating') !== -1 || value.indexOf('opin') !== -1) return 'reviews';
      if (value.indexOf('sell') !== -1 || value.indexOf('list') !== -1 || value.indexOf('price') !== -1) return 'sell';
      if (value.indexOf('pay') !== -1 || value.indexOf('qr') !== -1 || value.indexOf('transaction') !== -1 || value.indexOf('checkout') !== -1) return 'payment';
      if (value.indexOf('help') !== -1 || value.indexOf('support') !== -1 || value.indexOf('contact') !== -1 || value.indexOf('delivery') !== -1 || value.indexOf('order') !== -1) return 'support';
      if (value.indexOf('buy') !== -1 || value.indexOf('phone') !== -1 || value.indexOf('mobile') !== -1 || value.indexOf('model') !== -1 || value.indexOf('budget') !== -1) return 'buy';
      if (auth && (value.indexOf('order') !== -1 || value.indexOf('account') !== -1 || value.indexOf('profile') !== -1 || value.indexOf('dashboard') !== -1)) return 'account';
      return 'other';
    }

    function formatResponse(message, linkLabel, linkUrl) {
      if (!linkUrl) return message;
      return message + '<br><a class="inline-link" href="' + linkUrl + '" target="_blank" rel="noreferrer noopener">' + linkLabel + ' →</a>';
    }

    function respond(intent, typedText) {
      if (typedText) addMessage(typedText, 'user');
      var typing = document.createElement('div');
      typing.className = 'chat-bubble chat-bubble-agent chat-typing';
      typing.textContent = 'ReCell Chat is typing…';
      messages.appendChild(typing);
      messages.scrollTop = messages.scrollHeight;
      window.setTimeout(function () {
        if (typing.parentNode) typing.parentNode.removeChild(typing);
        var reply = { text: '', label: 'Learn more', url: links.browse };
        if (!auth && intent === 'account') {
          reply.text = 'I can answer product and payment questions before login. For personalized order or account help, please log in first.';
          reply.label = 'Log in';
          reply.url = window.location.pathname === '/accounts/login/' ? links.contact : '/accounts/login/';
        } else {
          switch (intent) {
            case 'buy':
              reply.text = auth
                ? 'Nice, I’ve got plenty of listings. Tell me your budget, preferred brand, or a feature you care about and I’ll point you to the best matches.'
                : 'Looking for a phone? I can help you compare models, price ranges, and condition so you find the right one.';
              reply.label = 'Browse phones';
              reply.url = links.browse;
              break;
            case 'sell':
              reply.text = auth
                ? 'Selling a phone is easier when your listing has clear photos and honest condition details. I can help you write a great title and price it right.'
                : 'Thinking of selling? I can explain what buyers want and how to make your listing stand out.';
              reply.label = 'Sell your phone';
              reply.url = links.sell;
              break;
            case 'payment':
              reply.text = auth
                ? 'On ReCell, payments are verified before delivery. After you pay, share the transaction details and I’ll guide you through the next step.'
                : 'Payments are handled securely on ReCell. I can explain how QR checkout works and how we verify the payment.';
              reply.label = 'Payment help';
              reply.url = links.contact;
              break;
            case 'support':
              reply.text = auth
                ? 'I can help with shipping, delivery status, order questions, or anything else about your purchase.'
                : 'I can answer questions about buying, selling, delivery, and payments before you sign in.';
              reply.label = 'Contact support';
              reply.url = links.contact;
              break;
            case 'specs':
              reply.text = 'If you want exact specifications, this is a reliable place to compare phone models and features.';
              reply.label = 'GSM Arena specs';
              reply.url = links.specs;
              break;
            case 'reviews':
              reply.text = 'Reviews are great for understanding how a phone feels in real life. Here’s a quick link to search for review videos.';
              reply.label = 'YouTube reviews';
              reply.url = links.reviews;
              break;
            case 'account':
              reply.text = auth
                ? 'Your dashboard has your listings, purchases, and profile info. I can still answer order or delivery questions here.'
                : 'Log in and I can give you personalised help with your account, orders, and saved listings.';
              reply.label = auth ? 'My dashboard' : 'Log in';
              reply.url = auth ? '/accounts/dashboard/' : '/accounts/login/';
              break;
            case 'chat':
              reply.text = 'Absolutely — ask me anything about ReCell, phones, or your orders and I’ll answer naturally.';
              reply.label = 'Ask a question';
              reply.url = links.browse;
              break;
            default:
              reply.text = auth
                ? 'Ask me about phones, listings, orders, delivery, or account details. I’ll keep it friendly and easy to follow.'
                : 'Ask me about phones, selling, payments, or what ReCell does. I’ll keep it simple and helpful.';
              reply.label = 'Browse phones';
              reply.url = links.browse;
              break;
          }
        }
        addMessage(formatResponse(reply.text, reply.label, reply.url), 'agent');
      }, 900);
    }

    function openChat() {
      var open = panel.hasAttribute('hidden');
      if (open) panel.removeAttribute('hidden'); else panel.setAttribute('hidden', 'hidden');
      widget.classList.toggle('is-open', open);
      widget.querySelector('[data-chat-toggle]').setAttribute('aria-expanded', String(open));
      if (open) window.setTimeout(function () { var input = panel.querySelector('input'); if (input) input.focus(); }, 80);
    }

    buildQuickActions();

    widget.addEventListener('click', function (event) {
      var toggle = event.target.closest('[data-chat-toggle]');
      if (toggle) {
        openChat();
        return;
      }
      var quick = event.target.closest('[data-chat-intent]');
      if (quick) respond(quick.getAttribute('data-chat-intent'));
    });

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var input = form.elements.message;
      var text = input.value.trim();
      if (!text) return;
      input.value = '';
      respond(chooseIntent(text), text);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', startReCellChat);
  else startReCellChat();
}());
