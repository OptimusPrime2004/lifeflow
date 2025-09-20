import React, { useState } from 'react';
import { TextField, Button, Select, MenuItem, FormControl, InputLabel, Typography, Box } from '@mui/material';

const DataForm = ({ title, fields, onSubmit }) => {
  const [formData, setFormData] = useState({});

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prevData => ({ ...prevData, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
    setFormData({});
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>{title}</Typography>
      <form onSubmit={handleSubmit}>
        {fields.map(field => (
          <FormControl fullWidth margin="normal" key={field.name}>
            {field.type === 'select' ? (
              <>
                <InputLabel>{field.label}</InputLabel>
                <Select
                  name={field.name}
                  value={formData[field.name] || ''}
                  label={field.label}
                  onChange={handleChange}
                  required
                >
                  {field.options.map(option => (
                    <MenuItem key={option.value} value={option.value}>
                      {option.label}
                    </MenuItem>
                  ))}
                </Select>
              </>
            ) : (
              <TextField
                name={field.name}
                label={field.label}
                type={field.type}
                value={formData[field.name] || ''}
                onChange={handleChange}
                variant="outlined"
                required
                fullWidth
              />
            )}
          </FormControl>
        ))}
        <Button type="submit" variant="contained" color="primary" fullWidth sx={{ mt: 1 }}>
          Submit
        </Button>
      </form>
    </Box>
  );
};

export default DataForm;