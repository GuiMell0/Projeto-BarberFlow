Funcionalidade: Processamento de pagamentos
  Cenário: Pagamento via PIX
    Quando processo um pagamento de "45.00" via "pix"
    Então o status do pagamento deve ser "paid"

  Cenário: Pagamento no local
    Quando processo um pagamento de "45.00" via "shop"
    Então o status do pagamento deve ser "waiting_local_payment"
