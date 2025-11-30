// frontend/src/AlertsDashboard.jsx (FINAL)

import React, { useState, useEffect } from 'react';
import { Box, Typography, CircularProgress, Alert, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip } from '@mui/material';
import axios from 'axios';
import WarningIcon from '@mui/icons-material/Warning';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';

// Função para buscar a probabilidade de falha de um único ativo
const fetchPrediction = async (assetId) => {
    try {
        const response = await axios.get(`/api/v1/predict/${assetId}/`);
        return response.data;
    } catch (error) {
        // Retorna um objeto de erro para que o Promise.all não falhe
        return { asset_id: assetId, failure_probability_72h: -1, status: 'ERRO' };
    }
};

// Função para buscar todos os ativos
const fetchAssets = async () => {
    try {
        const response = await axios.get('/api/v1/assets/');
        return response.data;
    } catch (error) {
        console.error('Erro ao buscar lista de ativos:', error);
        return [];
    }
};

const AlertsDashboard = ({ onSelectAsset }) => {
    const [alerts, setAlerts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const loadAlerts = async () => {
            try {
                const assetsResponse = await fetchAssets();
                // CORREÇÃO: Acessar a chave 'results' do DRF
                const assets = assetsResponse.results || assetsResponse; 
                
                if (assets.length === 0) {
                    setError("Nenhum ativo encontrado na API.");
                    return;
                }

                // Busca a previsão de falha para todos os ativos
                const predictionPromises = assets.map(asset => fetchPrediction(asset.asset_id));
                const predictions = await Promise.all(predictionPromises);

                // Filtra e ordena os alertas
                const sortedAlerts = predictions
                    .filter(p => p.failure_probability_72h >= 0) 
                    .sort((a, b) => b.failure_probability_72h - a.failure_probability_72h);
                
                setAlerts(sortedAlerts);
            } catch (err) {
                setError("Falha ao carregar o Dashboard. Verifique o servidor Django e a configuração de CORS.");
            } finally {
                setLoading(false);
            }
        };

        loadAlerts();
    }, []); 

    const renderStatusChip = (status, probability) => {
        const color = status === 'RISCO' ? 'error' : 'success';
        const icon = status === 'RISCO' ? <WarningIcon /> : <CheckCircleIcon />;
        
        return (
            <Chip 
                label={`${status} (${probability}%)`} 
                color={color} 
                icon={icon} 
                size="small"
            />
        );
    };

    if (loading) {
        return <Box sx={{ display: 'flex', justifyContent: 'center', mt: 5 }}><CircularProgress /></Box>;
    }

    if (error) {
        return <Alert severity="error">{error}</Alert>;
    }

    return (
        <Box>
            <Typography variant="h4" gutterBottom>
                Dashboard de Alertas Preditivos
            </Typography>
            <Typography variant="subtitle1" color="text.secondary" gutterBottom>
                Probabilidade de Falha nas Próximas 72 Horas (Priorizado)
            </Typography>

            <TableContainer component={Paper} sx={{ mt: 3 }}>
                <Table>
                    <TableHead>
                        <TableRow>
                            <TableCell>Ativo ID</TableCell>
                            <TableCell>Probabilidade de Falha (72h)</TableCell>
                            <TableCell>Status</TableCell>
                            <TableCell>Ações</TableCell>
                        </TableRow>
                    </TableHead>
                    <TableBody>
                        {alerts.map((alert) => (
                            <TableRow key={alert.asset_id}>
                                <TableCell component="th" scope="row">
                                    {alert.asset_id}
                                </TableCell>
                                <TableCell>{alert.failure_probability_72h}%</TableCell>
                                <TableCell>
                                    {renderStatusChip(alert.status, alert.failure_probability_72h)}
                                </TableCell>
                                <TableCell>
                                    <Chip 
                                        label="Ver Detalhes" 
                                        onClick={() => onSelectAsset(alert.asset_id)}
                                        variant="outlined"
                                        size="small"
                                    />
                                </TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </TableContainer>
        </Box>
    );
};

export default AlertsDashboard;
