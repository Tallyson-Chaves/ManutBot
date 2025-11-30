// frontend/src/theme.js

import { createTheme } from '@mui/material/styles';
import { red, blueGrey } from '@mui/material/colors';

// Cria um tema customizado
const theme = createTheme({
  palette: {
    primary: {
      main: blueGrey[900], // Cor primária escura (para o cabeçalho)
    },
    secondary: {
      main: red[500], // Cor secundária (para alertas de falha)
    },
    background: {
      default: '#f4f6f8', // Cor de fundo levemente cinza
    },
  },
  typography: {
    fontFamily: [
      'Roboto',
      '"Helvetica Neue"',
      'Arial',
      'sans-serif',
    ].join(','),
  },
  // Você pode adicionar mais customizações aqui (ex: espaçamento, componentes)
});

export default theme;
