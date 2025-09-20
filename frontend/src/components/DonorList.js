import React from 'react';
import { Card, CardContent, Typography, Grid, CardActionArea } from '@mui/material';

const DonorList = ({ donors, onSelectDonor }) => { 
  if (!donors || donors.length === 0) {
    return <Typography>No donors available at the moment.</Typography>;
  }

  return (
    <Grid container spacing={2} sx={{ maxHeight: '80vh', overflowY: 'auto', p:1 }}>
      {donors.map(donor => (
        <Grid item xs={12} key={donor.donor_id}>
          <Card elevation={2}>
            <CardActionArea onClick={() => onSelectDonor(donor.donor_id)}>
              <CardContent>
                <Typography variant="h6" component="h3" gutterBottom>
                  Donor ID: {donor.donor_id}
                </Typography>
                <Typography variant="body2">
                  <strong>Organ:</strong> {donor.organ}
                </Typography>
                <Typography variant="body2">
                  <strong>Blood Group:</strong> {donor.blood_group}
                </Typography>
                <Typography variant="body2">
                  <strong>Location:</strong> {donor.location_hospital_id}
                </Typography>
              </CardContent>
            </CardActionArea>
          </Card>
        </Grid>
      ))}
    </Grid>
  );
};

export default DonorList;