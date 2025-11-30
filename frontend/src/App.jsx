// frontend/src/App.jsx

import React, { useState } from 'react'; // Importe useState
import { AppBar, Toolbar, Typography, Box, Drawer, List, ListItem, ListItemText, ListItemIcon, Divider } from '@mui/material';
import DashboardIcon from '@mui/icons-material/Dashboard';
import SettingsIcon from '@mui/icons-material/Settings';
import AnalyticsIcon from '@mui/icons-material/Analytics';
import AlertsDashboard from './AlertsDashboard';
import AssetDetail from './AssetDetail'; // Importe o novo componente

const drawerWidth = 240;

// Componente de Layout Principal
function App() {

  // Estado para controlar a navegação
  const [selectedAssetId, setSelectedAssetId] = useState(null);

  const handleSelectAsset = (assetId) => {
    setSelectedAssetId(assetId);
  };

  const handleBack = () => {
    setSelectedAssetId(null);
  };

  return (
    <Box sx={{ display: 'flex' }}>
      {/* 1. App Bar (Cabeçalho) */}
      <AppBar 
        position="fixed" 
        sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}
      >
        <Toolbar>
          <Typography variant="h6" noWrap component="div">
            MineCare - Dashboard Preditivo
          </Typography>
        </Toolbar>
      </AppBar>

      {/* 2. Drawer (Menu Lateral) */}
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          [`& .MuiDrawer-paper`]: { width: drawerWidth, boxSizing: 'border-box' },
        }}
      >
        <Toolbar /> {/* Espaçador para ficar abaixo da App Bar */}
        <Box sx={{ overflow: 'auto' }}>
          <List>
            {/* Dashboard de Alertas - CHAMA handleBack para resetar a navegação */}
            <ListItem button key="Dashboard" onClick={handleBack}> 
              <ListItemIcon>
                <DashboardIcon />
              </ListItemIcon>
              <ListItemText primary="Dashboard de Alertas" />
            </ListItem>
            
           
          </List>
          <Divider />
          <List>
            {/* Configurações - Placeholder */}
            <ListItem button key="Config" onClick={() => alert('Configurações em desenvolvimento')}>
              <ListItemIcon>
                <SettingsIcon />
              </ListItemIcon>
              <ListItemText primary="Configurações" />
            </ListItem>
          </List>
        </Box>
      </Drawer>

      {/* 3. Conteúdo Principal */}
      <Box component="main" sx={{ flexGrow: 1, p: 3 }}>
        <Toolbar /> {/* Espaçador para o conteúdo não ficar atrás da App Bar */}

        {/* Lógica de Roteamento Simples */}
        {selectedAssetId ? (
          <AssetDetail assetId={selectedAssetId} onBack={handleBack} />
        ) : (
          <AlertsDashboard onSelectAsset={handleSelectAsset} />
        )}
      </Box>
    </Box>
  );
}

export default App;
