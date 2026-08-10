(function () {
  function startReCellChat() {
    var widget = document.querySelector('[data-chat-widget]');
    var panel = document.getElementById('recell-chat-panel');
    var messages = document.querySelector('[data-chat-messages]');
    var form = document.querySelector('[data-chat-form]');
    if (!widget || !panel || !messages || !form) return;

    var links = {
      browse: panel.getAttribute('data-browse-url'),
      sell: panel.getAttribute('data-sell-url'),
      contact: panel.getAttribute('data-contact-url')
    };

    var replies = {
      buy: ['I want to buy a phone', 'That’s exciting! I can help you find a good match. You’ll be able to compare price, condition, storage, and location on each listing.', 'Browse phones', 'browse'],
      sell: ['I want to sell my phone', 'Absolutely — adding clear photos and honest details helps your phone reach the right buyer quickly.', 'Sell your phone', 'sell'],
      payment: ['How does payment work?', 'Once you choose a phone, scan the payment QR and send us your transaction reference. We verify it before delivery begins.', 'Ask about payment', 'contact'],
      support: ['I need support', 'Of course. We can help with listings, payments, and delivery updates. Our team is available Sunday–Friday, 9:00 AM–7:00 PM.', 'Contact support', 'contact'],
      other: ['', 'I can help you browse phones, sell a device, understand QR payment, or reach our support team. Which one would you like to explore?', 'Browse phones', 'browse']
    };

    function addMessage(content, kind) {
      var bubble = document.createElement('div');
      bubble.className = 'chat-bubble chat-bubble-' + kind;
      bubble.innerHTML = content;
      messages.appendChild(bubble);
      messages.scrollTop = messages.scrollHeight;
    }

    function chooseIntent(text) {
      var value = text.toLowerCase();
      if (value.indexOf('sell') !== -1 || value.indexOf('list') !== -1) return 'sell';
      if (value.indexOf('pay') !== -1 || value.indexOf('qr') !== -1 || value.indexOf('transaction') !== -1) return 'payment';
      if (value.indexOf('help') !== -1 || value.indexOf('support') !== -1 || value.indexOf('contact') !== -1 || value.indexOf('delivery') !== -1) return 'support';
      if (value.indexOf('buy') !== -1 || value.indexOf('phone') !== -1 || value.indexOf('mobile') !== -1 || value.indexOf('price') !== -1) return 'buy';
      return 'other';
    }

    function respond(intent, typedText) {
      var response = replies[intent] || replies.other;
      if (typedText) addMessage(typedText, 'user');
      else addMessage(response[0], 'user');
      var typing = document.createElement('div');
      typing.className = 'chat-bubble chat-bubble-agent chat-typing';
      typing.textContent = 'ReCell Chat is typing…';
      messages.appendChild(typing);
      messages.scrollTop = messages.scrollHeight;
      window.setTimeout(function () {
        if (typing.parentNode) typing.parentNode.removeChild(typing);
        var url = links[response[3]] || links.browse;
        addMessage(response[1] + '<br><a class="inline-link" href="' + url + '">' + response[2] + ' →</a>', 'agent');
      }, 850);
    }

    widget.addEventListener('click', function (event) {
      var toggle = event.target.closest('[data-chat-toggle]');
      if (toggle) {
        var open = panel.hasAttribute('hidden');
        if (open) panel.removeAttribute('hidden'); else panel.setAttribute('hidden', 'hidden');
        widget.classList.toggle('is-open', open);
        toggle.setAttribute('aria-expanded', String(open));
        if (open) window.setTimeout(function () { var input = panel.querySelector('input'); if (input) input.focus(); }, 80);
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
