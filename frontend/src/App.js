import React, { useState, useEffect } from 'react';
import { ThemeProvider } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import theme from './theme';
import { AppBar, Toolbar, Typography, Container, Grid, Paper, Modal, Box, Fab } from '@mui/material';
import ChatIcon from '@mui/icons-material/Chat';
import { getDonors, findMatchesForDonor, addDonor, addRecipient, getOptions, calculateRoute, askAssistant } from './services/api';
import DonorList from './components/DonorList';
import MatchList from './components/MatchList';
import DataForm from './components/DataForm';
import Assistant from './components/Assistant';
import './App.css';

function App() {
  const [donors, setDonors] = useState([]);
  const [selectedDonor, setSelectedDonor] = useState(null);
  const [matches, setMatches] = useState([]);
  const [travelTimes, setTravelTimes] = useState({});
  const [hospitalOptions, setHospitalOptions] = useState([]);
  const [organOptions, setOrganOptions] = useState([]);
  const [bloodGroupOptions, setBloodGroupOptions] = useState([]);
  const [assistantModalOpen, setAssistantModalOpen] = useState(false);

  const handleOpenAssistant = () => setAssistantModalOpen(true);
  const handleCloseAssistant = () => setAssistantModalOpen(false);

  const fetchDonors = async () => {
    const donorData = await getDonors();
    setDonors(donorData);
  };

  useEffect(() => {
    fetchDonors();
    const fetchOptions = async () => {
      const hospitals = await getOptions('hospitals');
      const organs = await getOptions('organs');
      const bloodGroups = await getOptions('blood_types');
      setHospitalOptions(hospitals.map(h => ({ value: h.id, label: h.name })));
      setOrganOptions(organs.map(o => ({ value: o, label: o })));
      setBloodGroupOptions(bloodGroups.map(b => ({ value: b, label: b })));
    };
    fetchOptions();
  }, []);

  const handleSelectDonor = async (donorId) => {
    const donor = donors.find(d => d.donor_id === donorId);
    setSelectedDonor(donor);
    setMatches([]);
    setTravelTimes({});
    const matchData = await findMatchesForDonor(donorId);
    setMatches(matchData);
  };

  const handleSelectMatch = async (recipient) => {
    if (!selectedDonor) return;
    const routeInfo = await calculateRoute(selectedDonor.location_hospital_id, recipient.location_hospital_id);
    if (!routeInfo.error) {
      setTravelTimes(prevTimes => ({ ...prevTimes, [recipient.recipient_id]: routeInfo }));
    }
  };

  const handleAddDonor = async (donorData) => {
    const newDonor = { ...donorData, availability_time: new Date().toISOString() };
    await addDonor(newDonor);
    fetchDonors();
  };

  const handleAddRecipient = async (formData) => {
    const processedData = {
      ...formData,
      medical_status: parseInt(formData.medical_status, 10),
      pra_score: parseInt(formData.pra_score, 10),
      time_on_list_days: parseInt(formData.time_on_list_days, 10),
      age: parseInt(formData.age, 10),
      weight_kg: parseFloat(formData.weight_kg),
      waitlist_since: new Date().toISOString()
    };
    try {
      const response = await addRecipient(processedData);
      alert(`Recipient added successfully! Calculated Urgency Score: ${response.calculated_urgency_score}`);
    } catch (error) {
      alert("Failed to add recipient. Please check the data and try again.");
    }
  };

  const donorFormFields = [
    { name: 'donor_id', label: 'Donor ID', type: 'text' },
    { name: 'organ', label: 'Organ', type: 'select', options: organOptions },
    { name: 'blood_group', label: 'Blood Group', type: 'select', options: bloodGroupOptions },
    { name: 'location_hospital_id', label: 'Hospital', type: 'select', options: hospitalOptions },
    { name: 'age', label: 'Age', type: 'number' },
    { name: 'weight_kg', label: 'Weight (kg)', type: 'number' },
  ];

  const recipientFormFields = [
    { name: 'recipient_id', label: 'Recipient ID', type: 'text' },
    { name: 'organ_needed', label: 'Organ Needed', type: 'select', options: organOptions },
    { name: 'blood_group', label: 'Blood Group', type: 'select', options: bloodGroupOptions },
    { name: 'location_hospital_id', label: 'Hospital', type: 'select', options: hospitalOptions },
    { name: 'medical_status', label: 'Medical Status (1-10)', type: 'number' },
    { name: 'pra_score', label: 'PRA Score (0-100)', type: 'number' },
    { name: 'time_on_list_days', label: 'Days on Waitlist', type: 'number' },
    { name: 'age', label: 'Age', type: 'number' },
    { name: 'weight_kg', label: 'Weight (kg)', type: 'number' },
  ];

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <div className="App">
        <AppBar position="static">
          <Toolbar>
            <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
              Organ Transplant Coordination Platform
            </Typography>
          </Toolbar>
        </AppBar>
        <Container component="main" maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={4} lg={3}>
              <Paper sx={{ p: 2, display: 'flex', flexDirection: 'column', gap: 3, height: '100%' }}>
                <DataForm title="Add New Donor" fields={donorFormFields} onSubmit={handleAddDonor} />
                <DataForm title="Add New Recipient" fields={recipientFormFields} onSubmit={handleAddRecipient} />
              </Paper>
            </Grid>
            <Grid item xs={12} md={8} lg={5}>
              <Paper sx={{ p: 2, height: '100%' }}>
                <Typography variant="h5" component="h2" gutterBottom align="center">Available Donors</Typography>
                <DonorList donors={donors} onSelectDonor={handleSelectDonor} />
              </Paper>
            </Grid>
            <Grid item xs={12} md={12} lg={4}>
              <Paper sx={{ p: 2, height: '100%' }}>
                <MatchList 
                  matches={matches} 
                  donor={selectedDonor} 
                  onSelectMatch={handleSelectMatch} 
                  travelTimes={travelTimes} 
                />
              </Paper>
            </Grid>
          </Grid>
        </Container>

        <Fab 
          color="primary" 
          aria-label="chat" 
          onClick={handleOpenAssistant}
          sx={{ position: 'fixed', bottom: 32, right: 32 }}
        >
          <ChatIcon />
        </Fab>

        <Modal
          open={assistantModalOpen}
          onClose={handleCloseAssistant}
          aria-labelledby="assistant-modal-title"
        >
          <Box sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 400,
            bgcolor: 'background.paper',
            border: '2px solid #000',
            boxShadow: 24,
            p: 4,
            height: '70vh'
          }}>
            <Assistant />
          </Box>
        </Modal>
      </div>
    </ThemeProvider>
  );
}

export default App;