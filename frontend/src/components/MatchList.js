import React from 'react';
import { Card, CardContent, Typography, Box, Chip, Paper, CardActionArea } from '@mui/material';

const MatchList = ({ matches, donor, onSelectMatch, travelTimes }) => {
  if (!donor) {
    return (
        <Box sx={{ p: 2, border: '2px dashed #e0e0e0', borderRadius: 2, textAlign: 'center', height: '100%' }}>
            <Typography>Select a donor to see their matches.</Typography>
        </Box>
    );
  }

  if (matches.length === 0) {
    return <Typography>No compatible recipients found for Donor {donor.donor_id}.</Typography>;
  }

  return (
    <Box sx={{ maxHeight: '80vh', overflowY: 'auto', p:1 }}>
      <Typography variant="h5" component="h2" gutterBottom align="center">
        Top Matches for Donor {donor.donor_id}
      </Typography>
      {matches.map(recipient => {
        const routeInfo = travelTimes[recipient.recipient_id];
        return (
          <Card sx={{ mb: 2 }} elevation={2} key={recipient.recipient_id}>
            <CardActionArea onClick={() => onSelectMatch(recipient)}>
                <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                        <Typography variant="h6" component="h3">
                            ID: {recipient.recipient_id}
                        </Typography>
                        <Chip label={`Urgency: ${recipient.urgency_score}`} color="error" size="small" />
                    </Box>
                    <Typography variant="body2"><strong>Organ Needed:</strong> {recipient.organ_needed}</Typography>
                    <Typography variant="body2"><strong>Blood Group:</strong> {recipient.blood_group}</Typography>
                    <Typography variant="body2"><strong>Location:</strong> {recipient.location_hospital_id}</Typography>
                    {routeInfo && (
                        <Paper variant="outlined" sx={{ mt: 2, p: 1, backgroundColor: '#003816' }}>
                            {routeInfo.driving && (
                                <Typography variant="body2" sx={{ color: '#2e7d32' }}>
                                    🚗 Driving: {routeInfo.driving.travel_time_minutes} min ({routeInfo.driving.distance})
                                </Typography>
                            )}
                            {routeInfo.airlift && (
                                <Typography variant="body2" sx={{ color: '#66bb6a' }}>
                                    ✈️ Airlift: {routeInfo.airlift.travel_time_minutes} min ({routeInfo.airlift.distance})
                                </Typography>
                            )}
                        </Paper>
                    )}
                </CardContent>
            </CardActionArea>
          </Card>
        )
      })}
    </Box>
  );
};

export default MatchList;