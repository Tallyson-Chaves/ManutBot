// frontend/src/AssetDetail.jsx (FINAL)

import React, { useState, useEffect } from 'react';
import { 
    Box, Typography, CircularProgress, Alert, Paper, Grid, 
    Table, TableBody, TableCell, TableContainer, TableHead, TableRow, 
    Button, Snackbar 
} from '@mui/material';
import axios from 'axios';
import { Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';
import WarningIcon from '@mui/icons-material/Warning';

// Registra os componentes do Chart.js
ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const API_BASE_URL = 'http://localhost:8000'; // NOVO: URL base do Django

// Define as URLs da API
const API_URLS = {
    // Usamos 'asset' como filtro, conforme configurado no Django
    //telemetry: (assetId) => `/api/v1/telemetry/?asset=${assetId}&limit=100`, 
    //maintenance: (assetId) => `/api/v1/maintenance/?asset=${assetId}&limit=10`,
    telemetry: (assetId ) => `${API_BASE_URL}/api/v1/telemetry/?asset=${assetId}&limit=100`, 
    maintenance: (assetId) => `${API_BASE_URL}/api/v1/maintenance/?asset=${assetId}&limit=10`,
};

const AssetDetail = ({ assetId, onBack }) => {
    const [telemetryData, setTelemetryData] = useState(null);
    const [maintenanceHistory, setMaintenanceHistory] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    
    // ESTADOS PARA A FUNCIONALIDADE OMO (Snackbar)
    const [snackbarOpen, setSnackbarOpen] = useState(false);
    const [snackbarMessage, setSnackbarMessage] = useState('');
    const [snackbarSeverity, setSnackbarSeverity] = useState('success');

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            setError(null);
            try {
                // 1. Busca dados de Telemetria
                const telemetryRes = await axios.get(API_URLS.telemetry(assetId));
                // CORREÇÃO: Acessar a chave 'results' do DRF
                setTelemetryData(telemetryRes.data.results || telemetryRes.data); 

                // 2. Busca Histórico de Manutenção
                const maintenanceRes = await axios.get(API_URLS.maintenance(assetId));
                // CORREÇÃO: Acessar a chave 'results' do DRF
                setMaintenanceHistory(maintenanceRes.data.results || maintenanceRes.data); 

            } catch (err) {
                console.error("Erro ao buscar detalhes do ativo:", err);
                setError(`Falha ao carregar dados do ativo ${assetId}. Verifique o console para detalhes.`);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, [assetId]);

    // LÓGICA DA OMO
    const handleIssueOMO = () => {
        setSnackbarMessage(`OMO para o Ativo ${assetId} emitida com sucesso!`);
        setSnackbarSeverity('success');
        setSnackbarOpen(true);
    };

    const handleSnackbarClose = (event, reason) => {
        if (reason === 'clickaway') {
            return;
        }
        setSnackbarOpen(false);
    };
    // FIM DA LÓGICA DA OMO

    if (loading) {
        return <Box sx={{ display: 'flex', justifyContent: 'center', mt: 5 }}><CircularProgress /></Box>;
    }

    if (error) {
        return <Alert severity="error">{error}</Alert>;
    }

    // NOVO: Verificação de dados vazios após o carregamento
    if (!telemetryData || telemetryData.length === 0) {
        return <Alert severity="warning">Nenhum dado de telemetria encontrado para este ativo. Verifique se o ID do ativo está correto.</Alert>;
    }

    // --- Preparação dos Dados para o Gráfico ---
    // Adicionamos verificação de segurança para evitar falha no map
    const chartLabels = telemetryData.map(d => new Date(d.time).toLocaleTimeString());
    const vibrationData = telemetryData.map(d => parseFloat(d.vibration_rms || 0)); 


    const chartData = {
        labels: chartLabels,
        datasets: [
            {
                label: 'Vibração RMS (Últimas 100 Leituras)',
                data: vibrationData,
                borderColor: 'rgb(255, 99, 132)',
                backgroundColor: 'rgba(255, 99, 132, 0.5)',
                tension: 0.1,
            },
        ],
    };

    return (
        <Box>
            {/* CABEÇALHO COM BOTÃO OMO */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                <Typography variant="h4">
                    Detalhes do Ativo: {assetId}
                </Typography>
                
                {/* BOTÃO OMO */}
                <Button 
                    variant="contained" 
                    color="secondary" 
                    startIcon={<WarningIcon />}
                    onClick={handleIssueOMO}
                >
                    Emitir OMO
                </Button>
            </Box>
            
            <Typography variant="subtitle1" color="primary" onClick={onBack} sx={{ cursor: 'pointer', mb: 3 }}>
                &lt; Voltar para o Dashboard de Alertas
            </Typography>

            <Grid container spacing={3}>
                {/* Gráfico de Séries Temporais */}
                <Grid item xs={12} md={8}>
                    <Paper sx={{ p: 2 }}>
                        <Typography variant="h6" gutterBottom>
                            Série Temporal de Vibração
                        </Typography>
                        <Line data={chartData} />
                    </Paper>
                </Grid>

                {/* Histórico de Manutenção */}
                <Grid item xs={12} md={4}>
                    <Paper sx={{ p: 2 }}>
                        <Typography variant="h6" gutterBottom>
                            Últimas Manutenções
                        </Typography>
                        <TableContainer>
                            <Table size="small">
                                <TableHead>
                                    <TableRow>
                                        <TableCell>Data</TableCell>
                                        <TableCell>Tipo</TableCell>
                                        <TableCell>Duração (h)</TableCell>
                                    </TableRow>
                                </TableHead>
                                <TableBody>
                                    {/* Adicionamos verificação para evitar falha no map */}
                                    {(maintenanceHistory || []).map((m, index) => (
                                        <TableRow key={index}>
                                            <TableCell>{new Date(m.maintenance_date).toLocaleDateString()}</TableCell>
                                            <TableCell>{m.maintenance_type}</TableCell>
                                            <TableCell>{m.downtime_hours}</TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </TableContainer>
                    </Paper>
                </Grid>
            </Grid>
            
            {/* SNACKBAR (Notificação) */}
            <Snackbar 
                open={snackbarOpen} 
                autoHideDuration={6000} 
                onClose={handleSnackbarClose}
                anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
            >
                <Alert onClose={handleSnackbarClose} severity={snackbarSeverity} sx={{ width: '100%' }}>
                    {snackbarMessage}
                </Alert>
            </Snackbar>
        </Box>
    );
};

export default AssetDetail;
