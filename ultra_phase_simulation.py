% 물리 상수
c = 343;                     % [m/s]
f = 40353;                   % [Hz]
lambda = c/f;                % [m]
k = 2*pi/lambda;             % [1/m]

% 배열 설정
N = 4;                       % 소자 개수
d = 0.004;                   % 소자 간격 [m]
ref_mode = "center";         % (위상 기준점)

switch ref_mode
    case "center"
        x_pos = (-(N-1)/2:(N-1)/2)*d;  % 중심 기준 좌표
        x_ref = 0;                     % 배열 중심
    otherwise
        error('ref_mode는 "center"여야 합니다.');
end

switch ref_mode
    case "center", ref_label = '(0,0)';
end

% 조향 각도 (원거리 조향)
theta_deg = 0;                        % 목표 빔 각도(도)
theta = deg2rad(theta_deg);

% 유도한 위상식 적용
phi = k * (x_pos - x_ref) * sin(theta);   % 1xN, 라디안

% 인접 소자 위상차
dphi = k*d*sin(theta);  % rad
fprintf('Δφ (adjacent) = %.3f rad = %.2f deg\n', dphi, rad2deg(dphi));

% 격자(필드)
x_range = linspace(-0.30, 0.30, 2000);  % x축 60cm
y_min   = 0.003;                        % 소자 바로 앞 회피
y_range = linspace(y_min, 0.30, 800);   % y축 30cm
[X, Y] = meshgrid(x_range, y_range);
r_core = 2e-3;                           % 특이점 완화 반경

% 복소 압력 합성(1/r * e^{j(kr+phi)})
p = zeros(size(X));                      % 복소 압력(phasor)
for i = 1:N
    r = sqrt((X - x_pos(i)).^2 + (Y - 0).^2);
    r = max(r, r_core);
    p = p + exp(1j*(k.*r + phi(i)))./r;
end

% 시간평균 세기 및 정규화
I = abs(p).^2;                 % 세기 ∝ |p|^2
I = I ./ max(I(:));            % 피크=1
I_dB = 10*log10(I + 1e-12);    % 피크=0 dB

% 그래프
figure('Color','w');
imagesc(x_range, y_range, I_dB);
axis xy equal tight; colormap(jet); caxis([-40 0]); colorbar;
xlabel('x (m)'); ylabel('y (m)');
title(sprintf('시간평균 세기 (N=%d, \\theta=%d^\\circ, 기준점=%s)', ...
      N, theta_deg, ref_label));
hold on;
y_line = [y_min, max(y_range)];
x_line = x_ref + (y_line - y_min)*tan(theta);  % 기준점에서 그은 빔 축
plot(x_line, y_line, 'w--', 'LineWidth', 1);
hold off;