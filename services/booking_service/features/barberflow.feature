# language: pt
Funcionalidade: Agendamento de serviço na barbearia
  Como cliente autenticado
  Quero escolher serviço, barbeiro e horário
  Para confirmar meu atendimento sem depender de mensagens manuais

  Cenário: Agendamento realizado com sucesso
    Dado que existe o serviço "Hair Cut" custando "45.00"
    E o horário escolhido está disponível
    Quando o cliente confirma o agendamento via "pix"
    Então o agendamento deve ficar com status "confirmed"

  Cenário: Horário indisponível
    Dado que existe o serviço "Hair Cut" custando "45.00"
    E o horário escolhido já está reservado
    Quando o cliente tenta confirmar o agendamento via "pix"
    Então o sistema deve informar conflito de horário
