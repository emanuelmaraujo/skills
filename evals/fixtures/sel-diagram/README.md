# Pedidos

API recebe o pedido, grava no banco e publica em `orders`. O worker `billing` cobra e publica em `paid`.
O worker `shipping` lê `paid` e gera a etiqueta. Três falhas seguidas mandam a mensagem para `orders-dead`.
