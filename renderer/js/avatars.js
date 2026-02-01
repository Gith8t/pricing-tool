/* ========================================
   AiCFO - Pixel Art Avatar Generator
   ======================================== */

const AvatarGen = {
  // Skin tone palettes
  skinTones: [
    ['#fde0c3', '#f5c8a0', '#e8a87c'], // Light
    ['#f0c8a0', '#daa878', '#c08850'], // Medium light
    ['#c49060', '#a87048', '#8b5e3c'], // Medium
    ['#8b6040', '#704830', '#5a3828'], // Dark
  ],

  // Hair colors
  hairColors: [
    ['#2c1810', '#1a0e08'], // Black/Dark brown
    ['#8b6040', '#6b4830'], // Brown
    ['#c4883c', '#a06828'], // Blonde/Auburn
    ['#d44', '#a33'],       // Red
  ],

  // Eye color
  eyeColor: '#2c2c2c',

  // Shirt colors for variety
  shirtColors: [
    '#4a6fa5', '#5a8a5e', '#8a5a5e', '#5a5a8a',
    '#7a6a4a', '#4a7a7a', '#6a4a7a', '#3a5a7a',
    '#8b6040', '#5a7a5a', '#7a5a6a', '#4a6a5a'
  ],

  generateAvatar(canvas, opts) {
    const size = opts.size || 48;
    canvas.width = size;
    canvas.height = size;
    const ctx = canvas.getContext('2d');
    const scale = size / 16; // Base grid is 16x16

    ctx.imageSmoothingEnabled = false;

    const skin = this.skinTones[opts.skinTone || 0];
    const hair = this.hairColors[opts.hairColor || 0];
    const shirtIdx = opts.shirtColor || Math.floor(Math.random() * this.shirtColors.length);
    const shirt = this.shirtColors[shirtIdx % this.shirtColors.length];

    // Helper to draw a pixel
    function px(x, y, color) {
      ctx.fillStyle = color;
      ctx.fillRect(x * scale, y * scale, scale, scale);
    }

    // Background circle
    ctx.fillStyle = opts.bgColor || '#e8e8e3';
    ctx.beginPath();
    ctx.arc(size / 2, size / 2, size / 2, 0, Math.PI * 2);
    ctx.fill();

    // Draw face (centered in 16x16 grid)
    // Head shape - skin base
    for (let x = 5; x <= 10; x++) {
      for (let y = 3; y <= 9; y++) {
        px(x, y, skin[0]);
      }
    }
    // Jaw
    for (let x = 6; x <= 9; x++) {
      px(x, 10, skin[0]);
    }
    for (let x = 7; x <= 8; x++) {
      px(x, 11, skin[0]);
    }
    // Cheek shadow
    px(5, 7, skin[1]);
    px(10, 7, skin[1]);
    px(5, 8, skin[1]);
    px(10, 8, skin[1]);

    // Eyes
    px(6, 6, 'white');
    px(7, 6, 'white');
    px(9, 6, 'white');
    px(8, 6, 'white'); // bridge area skin
    px(8, 6, skin[0]);
    // Pupils
    px(7, 6, this.eyeColor);
    px(9, 6, this.eyeColor);

    // Nose
    px(8, 7, skin[1]);
    px(8, 8, skin[2]);

    // Mouth
    px(7, 9, '#c07060');
    px(8, 9, '#c07060');

    // Eyebrows
    px(6, 5, hair[1]);
    px(7, 5, hair[1]);
    px(9, 5, hair[1]);
    px(10, 5, hair[1]);

    // Hair styles
    if (opts.hairStyle === 0) {
      // Short/buzz
      for (let x = 5; x <= 10; x++) {
        px(x, 2, hair[0]);
        px(x, 3, hair[0]);
      }
      px(4, 3, hair[0]);
      px(4, 4, hair[0]);
      px(11, 3, hair[0]);
      px(11, 4, hair[0]);
    } else if (opts.hairStyle === 1) {
      // Side part
      for (let x = 4; x <= 10; x++) {
        px(x, 2, hair[0]);
      }
      for (let x = 4; x <= 11; x++) {
        px(x, 3, hair[0]);
      }
      px(4, 4, hair[0]);
      px(4, 5, hair[0]);
      px(11, 4, hair[0]);
    } else if (opts.hairStyle === 2) {
      // Long/flowing (for women often)
      for (let x = 4; x <= 11; x++) {
        px(x, 1, hair[0]);
        px(x, 2, hair[0]);
      }
      for (let x = 4; x <= 11; x++) {
        px(x, 3, hair[0]);
      }
      px(4, 4, hair[0]); px(4, 5, hair[0]); px(4, 6, hair[0]); px(4, 7, hair[0]); px(4, 8, hair[0]);
      px(11, 4, hair[0]); px(11, 5, hair[0]); px(11, 6, hair[0]); px(11, 7, hair[0]); px(11, 8, hair[0]);
      px(3, 5, hair[0]); px(3, 6, hair[0]); px(3, 7, hair[0]);
      px(12, 5, hair[0]); px(12, 6, hair[0]); px(12, 7, hair[0]);
    } else if (opts.hairStyle === 3) {
      // Curly/voluminous
      for (let x = 3; x <= 12; x++) {
        px(x, 1, hair[0]);
      }
      for (let x = 3; x <= 12; x++) {
        px(x, 2, hair[0]);
      }
      for (let x = 4; x <= 11; x++) {
        px(x, 3, hair[0]);
      }
      px(3, 3, hair[0]); px(3, 4, hair[0]); px(3, 5, hair[0]);
      px(12, 3, hair[0]); px(12, 4, hair[0]); px(12, 5, hair[0]);
      px(4, 4, hair[0]);
      px(11, 4, hair[0]);
    }

    // Neck
    px(7, 11, skin[1]);
    px(8, 11, skin[1]);

    // Shirt/collar
    for (let x = 5; x <= 10; x++) {
      px(x, 12, shirt);
      px(x, 13, shirt);
    }
    for (let x = 4; x <= 11; x++) {
      px(x, 14, shirt);
      px(x, 15, shirt);
    }
    // Collar detail
    px(7, 12, '#fff');
    px(8, 12, '#fff');

    // Ears
    px(4, 6, skin[1]);
    px(4, 7, skin[1]);
    px(11, 6, skin[1]);
    px(11, 7, skin[1]);
  },

  createAvatarElement(opts, size) {
    const canvas = document.createElement('canvas');
    this.generateAvatar(canvas, {
      size: size || 48,
      skinTone: opts.skinTone || 0,
      hairColor: opts.hairColor || 0,
      hairStyle: opts.hairStyle || 0,
      gender: opts.gender || 'male',
      shirtColor: opts.shirtColor,
      bgColor: opts.bgColor
    });
    return canvas;
  }
};
