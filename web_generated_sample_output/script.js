(function() {
  const inputField = document.querySelector('.input-field input');
  const buttonsContainer = document.querySelector('.button-group');

  const clearButton = document.createElement('button');
  clearButton.textContent = 'C';
  clearButton.classList.add('clear-button');
  buttonsContainer.appendChild(clearButton);

  const operatorButtons = ['+', '-', '*', '/'].map(operator => {
    const button = document.createElement('button');
    button.textContent = operator;
    button.classList.add(`operator-button ${operator === '*' || operator === '/' ? 'equal-button' : ''}`);
    button.addEventListener('click', handleOperatorButtonClick);
    return button;
  });

  buttonsContainer.appendChild(...operatorButtons);

  const numberButtons = Array.from({ length: 10 }, (_, i) => (i + 1)).map(number => {
    const button = document.createElement('button');
    button.textContent = `${number}`;
    button.classList.add(`number-button ${number === '.' ? 'decimal-button' : ''}`);
    button.addEventListener('click', handleNumberButtonClick);
    return button;
  });

  buttonsContainer.appendChild(...numberButtons);

  const equalButton = document.createElement('button');
  equalButton.textContent = '=';
  equalButton.classList.add('equal-button');
  buttonsContainer.appendChild(equalButton);

  function handleNumberButtonClick(event) {
    if (inputField.value === '0' || inputField.value.includes('.')) {
      inputField.value = event.target.textContent;
    } else {
      inputField.value += event.target.textContent;
    }
  }

  function handleOperatorButtonClick(event) {
    const operatorValue = event.target.textContent;
    if (inputField.value === '0' || operatorValue === '=') {
      return;
    }
    let lastNumber = parseFloat(inputField.value);
    let lastOperation = inputField.dataset.lastOperation;

    switch (lastOperation) {
      case '+':
        lastNumber += parseFloat(operatorValue);
        break;
      case '-':
        lastNumber -= parseFloat(operatorValue);
        break;
      case '*':
        lastNumber *= parseFloat(operatorValue);
        break;
      case '/':
        if (parseFloat(operatorValue) === 0) {
          inputField.value = 'Error';
          return;
        }
        lastNumber /= parseFloat(operatorValue);
        break;
    }

    inputField.value = `${lastNumber}`;
    inputField.dataset.lastOperation = operatorValue;
  }

  const clearButtonElement = document.querySelector('.clear-button');
  clearButtonElement.addEventListener('click', () => {
    inputField.value = '0';
    inputField.dataset.lastOperation = undefined;
  });
})();