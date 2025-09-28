import React, { useEffect, useState } from 'react';
import {
  Box, CssBaseline, AppBar, Toolbar, Typography, Drawer, List, ListItem, ListItemText,
  CircularProgress, Card, CardContent
} from '@mui/material';
import axios from 'axios';

const drawerWidth = 240;

function App() {
  const [apod, setApod] = useState(null);
  const [asteroidStats, setAsteroidStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const apodResp = await axios.get('/apod/today');
        const statsResp = await axios.get('/asteroids/stats');
        setApod(apodResp.data);
        setAsteroidStats(statsResp.data);
      } catch (e) {
        console.error("Failed to fetch data", e);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  return (
    <Box sx={{ display: 'flex' }}>
      <CssBaseline />
      <AppBar position="fixed" sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
        <Toolbar>
          <Typography variant="h6" noWrap>NASA Explorer</Typography>
        </Toolbar>
      </AppBar>
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          [`& .MuiDrawer-paper`]: { width: drawerWidth, boxSizing: 'border-box' },
        }}
      >
        <Toolbar />
        <List>
          <ListItem button><ListItemText primary="Asteroids Stats" /></ListItem>
          <ListItem button><ListItemText primary="APOD" /></ListItem>
          {/* Добавьте пункты для планет и прочего */}
        </List>
      </Drawer>
      <Box component="main" sx={{ flexGrow: 1, p: 3, mt: 8 }}>
        {loading ? <CircularProgress /> : (
          <>
            <Card sx={{ mb: 3 }}>
              <CardContent>
                <Typography variant="h5">Astronomy Picture of the Day</Typography>
                {apod && <>
                  <Typography variant="h6">{apod.title}</Typography>
                  <img src={apod.url} alt={apod.title} style={{ maxWidth: '100%', borderRadius: 8 }} />
                  <Typography>{apod.explanation}</Typography>
                </>}
              </CardContent>
            </Card>
            <Card>
              <CardContent>
                <Typography variant="h5">Asteroids Stats</Typography>
                {asteroidStats && <>
                  <Typography>Total Close Approaches: {asteroidStats.count}</Typography>
                  <Typography>Min Miss Distance (km): {asteroidStats.min_miss_km?.toFixed(2)}</Typography>
                  <Typography>Max Miss Distance (km): {asteroidStats.max_miss_km?.toFixed(2)}</Typography>
                  <Typography>Average Miss Distance (km): {asteroidStats.avg_miss_km?.toFixed(2)}</Typography>
                </>}
              </CardContent>
            </Card>
          </>
        )}
      </Box>
    </Box>
  );
}

export default App;
